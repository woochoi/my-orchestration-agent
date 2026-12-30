"""기획 노드만 시험한다. 입력마다 두 번 나누게 하고 사람의 분업안과 나란히 보여 준다. 검색은 하지 않는다."""
import json
import time
from concurrent.futures import ThreadPoolExecutor

from langchain_core.callbacks import get_usage_metadata_callback

from graph import LEAD_MODEL, ROOT, make_plan

RUNS = 2


def one(job):
    item, run = job
    t0 = time.time()
    with get_usage_metadata_callback() as cb:
        plan = make_plan(item["input"])   # human_split 은 넘기지 않는다
    tokens = sum(u["total_tokens"] for u in cb.usage_metadata.values())
    return {"id": item["id"], "run": run, "seconds": round(time.time() - t0, 1), "tokens": tokens,
            "plan": plan.model_dump()}


if __name__ == "__main__":
    inputs = json.loads((ROOT / "data" / "inputs.json").read_text(encoding="utf-8"))["inputs"]
    inputs.append({"id": "one_sentence", "human_split": [],   # 짧은 한 문장에 주장이 여럿 든 입력
                   "input": "소득이 먼저 줄어드는 직업 순위, 1위는 AI가 대신 못 하는 일이었습니다."})
    jobs = [(i, r) for i in inputs for r in range(1, RUNS + 1)]
    with ThreadPoolExecutor(len(jobs)) as pool:
        results = list(pool.map(one, jobs))

    out = ROOT / "output" / "plan_check.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({"model": LEAD_MODEL, "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")

    for item in inputs:
        print(f"\n===== {item['id']}: {item['input']}")
        print(f"사람 {len(item['human_split'])}개: " + " / ".join(h["title"] for h in item["human_split"]))
        for r in (r for r in results if r["id"] == item["id"]):
            p = r["plan"]
            print(f"\n[{r['run']}회] {len(p['tasks'])}개, 전략 {p['wants_strategy']}, {r['tokens']:,}토큰, {r['seconds']}초 | {p['reason']}")
            for t in p["tasks"]:
                print(f"  - {t['title']} {t['videos']}\n      주장: {t['claim']}\n      제외: {t['exclude']}")
