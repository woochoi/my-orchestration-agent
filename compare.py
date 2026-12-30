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

RUNS = 2
OUT = g.ROOT / "output" / "compare"
INPUTS = {i["id"]: i["input"] for i in json.loads((g.ROOT / "data" / "inputs.json").read_text(encoding="utf-8"))["inputs"]}


OFFICIAL = json.loads((g.ROOT / "data" / "official_sources.json").read_text(encoding="utf-8"))


def is_official(url: str) -> bool:
    """정부, 연구 기관, 국제기구, 대학, 논문인지 도메인으로 가린다. 다른 곳에 다시 올라온 기관 보고서는 주소로 센다."""
    host = "." + g.domain(url)
    return any(host.endswith("." + d) for group in OFFICIAL["domains"].values() for d in group) or url.partition("?")[0] in OFFICIAL["reposts"]


def measure(out: dict) -> dict:
    cards = out["result"]["cards"]
    claims = [c for c in cards if c["kind"] == "주장 검증"]
    used = [e for c in cards for e in c["support"] + c["against"]]
    fake = [d for c in cards for d in c["dropped"] if d["why"] != "영상은 판정 근거로 쓰지 않음"]
    texts = [e for e in used if not g.is_video(e["url"])]
    official = sum(is_official(e["url"]) for e in texts)
    pct = lambda a, b: round(100 * a / b) if b else None
    return {
        "주장 수": len(cards),
        "찬반 모두 있는 주장(%)": pct(sum(bool(c["support"] and c["against"]) for c in claims), len(claims)),
        "원문에 있는 인용문(%)": pct(len(used), len(used) + len(fake)),
        "출처 도메인 수": len({g.domain(e["url"]) for e in used}),
        "근거 수": len(used),
        "기관 자료 수": official,
        "영상을 뺀 근거 수": len(texts),
        "기관 자료(%)": pct(official, len(texts)),
        "점검에 걸린 주장": sum(bool(c["problems"]) for c in cards),
        "검색": out["stats"]["calls"]["search_web"],
        "자막": out["stats"]["calls"]["read_video"],
        "토큰": out["stats"]["tokens"],
        "시간(초)": out["stats"]["seconds"],
    }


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
