"""팀과 단일 에이전트를 같은 모델로 비교한다. 실행: python compare.py [입력 id ...]
이미 끝난 실행은 output/compare 에서 읽으므로, 중간에 멈춰도 이어서 돌릴 수 있다."""
import json
import os
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor

MODEL = "gpt-5.6-terra"
os.environ["LEAD_MODEL"] = os.environ["WORKER_MODEL"] = MODEL   # graph 를 불러오기 전에 모델을 하나로 맞춘다
os.environ["FALLBACK"] = "off"   # 한쪽만 Claude 로 바뀌면 비교가 공정하지 않다

import graph as g  # noqa: E402
from baseline import run_single  # noqa: E402
from metrics import is_official, measure  # noqa: E402

RUNS = 2
OUT = g.ROOT / "output" / "compare"
INPUTS = {i["id"]: i["input"] for i in json.loads((g.ROOT / "data" / "inputs.json").read_text(encoding="utf-8"))["inputs"]}


def cached(name: str, make) -> dict:
    path = OUT / f"{name}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    out = make()
    if bad := [c["error"] for c in out.get("cards", []) if c["error"]]:   # 실패가 섞인 실행은 저장하지 않는다
        raise RuntimeError(f"워커 실패: {bad[0]}")
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    path.with_suffix(".md").write_text(g.to_markdown(out), encoding="utf-8")
    return out


def pair(job: tuple) -> dict | None:
    """팀을 돌린 뒤, 단일 에이전트에게 팀이 방금 실제로 쓴 호출 수를 예산으로 준다."""
    key, run = job
    try:
        team = cached(f"{key}_{run}_team", lambda: g.run_team(INPUTS[key]))
        calls = team["stats"]["calls"]
        # 팀이 영상을 안 읽었어도 단일 에이전트에게는 워커 한 명만큼 허용한다
        solo = cached(f"{key}_{run}_single", lambda: run_single(
            INPUTS[key], calls["search_web"], max(calls["read_video"], g.VIDEO_BUDGET), MODEL))
        return {"input": key, "run": run, "team": measure(team), "single": measure(solo)}
    except Exception:
        print(f"[{key} {run}회 실패]\n{traceback.format_exc()[-1500:]}")


if __name__ == "__main__":
    keys = sys.argv[1:] or list(INPUTS)
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(k, r) for k in keys for r in range(1, RUNS + 1)]
    with ThreadPoolExecutor(len(jobs)) as pool:
        rows = [r for r in pool.map(pair, jobs) if r]
    (g.ROOT / "output" / "compare.json").write_text(
        json.dumps({"model": MODEL, "rows": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    others = {g.domain(e["url"]) for p in OUT.glob("*.json") for c in json.loads(p.read_text(encoding="utf-8"))["result"]["cards"]
              for e in c["support"] + c["against"] if not g.is_video(e["url"]) and not is_official(e["url"])}
    print("기관 자료로 세지 않은 도메인:", ", ".join(sorted(others)))
    for r in rows:
        print(f"\n{r['input']} {r['run']}회{'':14}팀      단일")
        for k in r["team"]:
            print(f"  {k:<20}{r['team'][k]!s:>8}{r['single'][k]!s:>10}")
