"""픽셀 오피스를 데모 화면에 넣는다. agent_visualizer.py 와 office.html 은 agent-visualizer 스킬에서 복사했다."""
import json
from pathlib import Path

import graph as g
from agent_visualizer import Office

PAGE = Path(__file__).with_name("office.html")
HEIGHT = 620


def open_office(directory) -> Office | None:
    """실행 하나의 기록과 실시간 화면. 열지 못해도 팀 실행은 막지 않는다."""
    try:
        return Office(directory, open_browser=False)
    except OSError as e:
        print("픽셀 오피스를 열지 못했습니다:", type(e).__name__)
        return None


def read(path) -> list:
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]


def rows(out: dict) -> list:
    """다시 볼 기록. 오피스를 연동하기 전에 저장한 실행은 단계별 시각으로 만든다(검색은 순간이 남아 있지 않아 끝에 합계만 보인다)."""
    if out.get("office"):
        return out["office"]
    cards, found, reviews = out["cards"], [], 0

    def add(t, kind, label, agent="", **kw):
        found.append({"t": t, "kind": kind, "agent": agent, "label": str(label)[:90], **kw})

    for s in out.get("spans", []):
        step = s["name"]
        add(s["start"], "review" if step == "review" else "plan", g.DOING[step])
        if step == "synthesize":
            add(s["end"], "finish", "보고서 완성", chars=len(out["result"]["answer"]))
        else:
            reviews += step == "review"
            todo = [c for c in cards if c["round"] == reviews + 1]
            add(s["end"], step, g.handoff(step, todo))
    for c in cards:
        again = any(o["idx"] == c["idx"] and o["round"] < c["round"] for o in cards)
        name, n = g.worker_name(c["idx"], again), c["calls"]["search_web"]
        add(c["start"], "start", c["title"], name)
        if c["error"]:
            add(c["end"], "error", c["error"].partition(":")[0], name, searches=n)
        else:
            add(c["end"], "deliver", f"판정: {c['verdict']}", name, searches=n)
    found.sort(key=lambda r: r["t"])   # 시각이 같으면 넣은 순서를 지킨다
    t0 = found[0]["t"] if found else 0
    return [{**r, "t": round(r["t"] - t0, 4)} for r in found]


def replay_html(out: dict) -> str:
    # 과제 제목은 모델이 쓴 글이므로 </script> 같은 글자가 태그로 읽히지 않게 막는다
    data = json.dumps(rows(out), ensure_ascii=False).replace("<", "\\u003c")
    return PAGE.read_text(encoding="utf-8").replace("<script>", f"<script>window.OFFICE_ROWS={data}</script>\n<script>", 1)
