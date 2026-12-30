"""데모 화면. 실행: streamlit run app.py
입력을 넣으면 팀이 기획부터 종합까지 일하는 과정과, 워커마다 받은 일과 돌려준 결과를 보여 준다."""
import json
import os
import re
import time

import altair as alt
import streamlit as st

import graph as g
import office_view

COLOR = {"사실": "green", "과장": "orange", "사실 아님": "red", "판단 보류": "gray"}
ROLE = {"코디네이터": "#64748b", "워커": "#2563eb", "추가한 워커": "#0d9488", "다시 맡은 워커": "#ea580c"}
STEP = {"plan": "① 기획", "review": "③ 점검", "synthesize": "④ 종합"}
DEMO = g.ROOT / "output" / "demo"
OFFICE = os.environ.get("AGENT_VISUALIZER", "1") != "0"   # 0 이면 픽셀 오피스를 끈다
INPUTS = json.loads((g.ROOT / "data" / "inputs.json").read_text(encoding="utf-8"))["inputs"]


def esc(text) -> str:
    """웹에서 가져온 글이 마크다운으로 해석되지 않게 한다('22~25세 … 3~4분위'의 취소선, 그림, 링크, 수식)."""
    return re.sub(r"([\\`*_~$\[\]<>#|:!])", r"\\\1", str(text)).replace("\n", "  \n")


def saved() -> dict:
    """화면에서 고를 수 있는 저장된 실행. 이름 → 파일"""
    found = {f"데모 실행 · {p.stem}": p for p in sorted(DEMO.glob("*.json"), reverse=True)}
    found |= {f"비교 실행 · {p.stem.removesuffix('_team')}": p
              for p in sorted((g.ROOT / "output" / "compare").glob("*_team.json"))}
    redo = g.ROOT / "output" / "v2" / "compare" / "full_2_team.json"
    return found | ({"다시 맡긴 실행 · full 이전 버전": redo} if redo.exists() else {})


def role(card: dict, cards: list) -> str:
    if card["round"] == 1:
        return "워커"
    return "다시 맡은 워커" if any(c["idx"] == card["idx"] and c["round"] < card["round"] for c in cards) else "추가한 워커"


def timeline(out: dict):
    cards = sorted(out["cards"], key=lambda c: (c["round"], c["idx"]))
    rows = [{"이름": STEP[s["name"]], "역할": "코디네이터", **s} for s in out.get("spans", [])]
    rows += [{"이름": f"워커 {c['idx'] + 1}", "역할": role(c, cards), "start": c["start"], "end": c["end"]} for c in cards]
    if not rows:
        return
    t0 = min(r["start"] for r in rows)
    rows.sort(key=lambda r: r["start"])
    data, seen = [], {}
    for r in rows:
        seen[r["이름"]] = n = seen.get(r["이름"], 0) + 1
        a, b = r["start"] - t0, r["end"] - t0
        data.append({"이름": r["이름"] + (f" ({n}번째)" if n > 1 else ""), "역할": r["역할"],
                     "시작": round(a, 1), "끝": round(b, 1), "걸린 시간": f"{b - a:.1f}초"})
    base = alt.Chart(alt.Data(values=data)).encode(
        y=alt.Y("이름:N", sort=[d["이름"] for d in data], title=None, axis=alt.Axis(labelLimit=200, labelOverlap=False)))
    bars = base.mark_bar(height=16, cornerRadius=3).encode(
        x=alt.X("시작:Q", title="시작한 뒤 지난 시간(초)", scale=alt.Scale(domain=[0, 1.12 * max(d["끝"] for d in data)], nice=False)), x2="끝:Q",
        color=alt.Color("역할:N", scale=alt.Scale(domain=list(ROLE), range=list(ROLE.values())),
                        legend=alt.Legend(orient="top", title=None)),
        tooltip=["이름:N", "역할:N", "시작:Q", "끝:Q", "걸린 시간:N"])
    text = base.mark_text(align="left", dx=5, color="#64748b").encode(x="끝:Q", text="걸린 시간:N")
    st.altair_chart((bars + text).properties(height=alt.Step(28)), width="stretch")
    first = [c for c in cards if c["round"] == 1]
    both = min(c["end"] for c in first) - max(c["start"] for c in first) if len(first) > 1 else 0
    if both > 0:
        st.caption(f"첫 바퀴 워커 {len(first)}명이 {both:.1f}초 동안 모두 함께 일했습니다.")


def evidence(e: dict, why: str = ""):
    link = f"[{esc(g.domain(e['url']))}](<{e['url']}>)" if re.match(r"https?://[^\s<>]+$", e["url"]) else esc(e["url"])
    st.markdown(f"- {esc(e['text'])} ({link}, {e['year'] or '연도 모름'})" + (f" — **{esc(why)}**" if why else ""))
    st.caption(f"원문: “{esc(e['quote'][:400])}{'…' if len(e['quote']) > 400 else ''}”")


def worker_box(c: dict, cards: list):
    who = role(c, cards)
    bad = c["error"] or c["problems"]
    label = (f"워커 {c['idx'] + 1} · {esc(c['title'])} · :{COLOR[c['verdict']]}[**{c['verdict']}**]"
             + (f" · {who}" if who != "워커" else "") + (" · ⚠️ 점검에 걸림" if bad else ""))
    with st.expander(label):
        st.caption(f"검색 {c['calls']['search_web']}번 · 자막 {c['calls']['read_video']}번 · 읽은 자료 {c['pages']}개 · "
                   f"{c['tokens']:,} 토큰 · {c['end'] - c['start']:.1f}초")
        if bad:
            st.warning("코드 점검: " + esc(c["error"] or "; ".join(c["problems"])))
        left, right = st.columns([2, 3])
        with left:
            st.markdown("**받은 일**")
            st.markdown(esc(c["order"]))
        with right:
            st.markdown("**돌려준 결과**")
            st.markdown(f":{COLOR[c['verdict']]}[**{c['verdict']}**] {esc(c['reason'])}")
            for side, name in (("support", "뒷받침하는 근거"), ("against", "반박하는 근거")):
                st.markdown(f"**{name} {len(c[side])}개**")
                for e in c[side]:
                    evidence(e)
            if c["missing"]:
                st.markdown(f"**찾지 못한 점** {esc(c['missing'])}")
            if c.get("leads"):
                st.markdown(f"**범위 밖에서 발견한 것** {esc(c['leads'])}")
            if c["loose_numbers"]:
                st.caption("인용문에서 확인되지 않은 수치: " + esc(", ".join(c["loose_numbers"])))
            if c["dropped"]:
                st.markdown(f"**코드가 버린 근거 {len(c['dropped'])}개**")
                for e in c["dropped"]:
                    evidence(e, e["why"])


def show_plan(out: dict):
    if not out["tasks"]:
        return
    cards = {c["idx"]: c for c in g.latest(out["cards"])}
    new = {c["idx"] for c in out["cards"] if role(c, out["cards"]) == "추가한 워커"}
    st.markdown(f"**코디네이터가 나눈 과제 {len(out['tasks'])}개** — {esc(out['plan_reason'])}")
    if "saw_videos" in out:
        st.caption("출처를 알아야 하는 질문이라 영상 목록을 먼저 보고 나눴습니다." if out["saw_videos"] else "질문만 보고 나눈 뒤 관련 영상을 붙였습니다.")
    for i, t in enumerate(out["tasks"]):
        now = f":{COLOR[cards[i]['verdict']]}[{cards[i]['verdict']}]" if i in cards else ":blue[일하는 중]"
        st.markdown(f"{i + 1}. **{esc(t['title'])}** {'(점검 뒤 추가) ' if i in new else ''}— {esc(t['claim'])} · {now}")


def show_review(out: dict):
    again = [c for c in out["cards"] if role(c, out["cards"]) == "다시 맡은 워커"]
    new = [c for c in out["cards"] if role(c, out["cards"]) == "추가한 워커"]
    st.markdown(f"**점검** 다시 맡긴 과제 {len(again)}개, 새로 더한 과제 {len(new)}개")
    if out["review_note"]:
        st.caption(esc(out["review_note"]))
    for f in out.get("findings", []):
        st.markdown(f"- 새 발견: {esc(f)}")
    for c in again:
        why = c["order"].partition("[고칠 점] ")[2].partition("\n")[0]
        old = next(o for o in out["cards"] if o["idx"] == c["idx"] and o["round"] < c["round"])
        st.markdown(f"- 워커 {c['idx'] + 1}: {esc(why)} → 판정 {old['verdict']}에서 {c['verdict']}, "
                    + ("다시 점검에 걸림" if c["problems"] or c["error"] else "점검 통과")
                    + ("" if c in g.latest(out["cards"]) else ". 더 나빠져 처음 결과를 씀"))


def show_result(out: dict):
    r, s = out["result"], out["stats"]
    st.subheader("답변")
    st.markdown(esc(r["answer"]))
    for w in r["warnings"]:
        st.warning(esc(w))
    if r.get("revised"):
        st.caption(f"처음 쓴 답변에서 판정과 다른 문장 {len(r['revised'])}개를 찾아 고쳤습니다.")
    if claude := [m for m in s["models"].get("used", []) if m.startswith("claude")]:
        st.info(f"실행 중 OpenAI 한도에 걸려 Claude로 이어서 처리했습니다. ({', '.join(claude)})")
    cols = st.columns(4)
    for col, (k, v) in zip(cols, {"워커": f"{len(out['cards'])}명", "검색": f"{s['calls']['search_web']}번",
                                  "토큰": f"{s['tokens'] / 10000:.1f}만", "걸린 시간": f"{s['seconds']:.0f}초"}.items()):
        col.metric(k, v)
    st.subheader("주장 검증표")
    for c in r["cards"]:
        was = f" (점검을 통과하지 못해 {c['changed_from']}에서 바꿈)" if "changed_from" in c else ""
        st.markdown(f"**{c['idx'] + 1}. {esc(c['claim'])}** :{COLOR[c['verdict']]}-badge[{c['verdict']}]{was}  \n{esc(c['reason'])}")
    if r["strategies"]:
        st.subheader("전략 카드")
        for x in r["strategies"]:
            with st.container(border=True):
                when = f" · {esc(x['when'])}" if x.get("when") else ""
                st.markdown(f"**{x['who']}{when}** {':gray-badge[불확실]' if x['uncertain'] else ''}  \n**{esc(x['action'])}**  \n"
                            f"{esc(x['reason'])}  \n:gray[근거가 된 주장: {', '.join(map(str, x['refs']))}]")


def show_process(out: dict):
    show_plan(out)
    st.markdown("**누가 언제 일했나**")
    timeline(out)
    show_review(out)


def show_workers(out: dict):
    st.subheader("워커마다 받은 일과 돌려준 결과")
    for c in sorted(out["cards"], key=lambda c: (c["round"], c["idx"])):
        worker_box(c, out["cards"])


def run_live(question: str) -> dict:
    """팀을 돌리면서 끝난 단계부터 화면에 그린다."""
    st.subheader(esc(question))
    office = office_view.open_office(g.ROOT / ".agent-runs") if OFFICE else None
    if office:
        st.iframe(office.url + "#embed", height=office_view.HEIGHT)
    try:
        out = follow(question, office)
        if office:
            office.emit("finish", label="보고서 완성", chars=len(out["result"]["answer"]))
            out["office"] = office_view.read(office.path)   # 저장해 두면 나중에 그대로 다시 볼 수 있다
    except BaseException:   # 사용자가 화면을 새로 고쳐 중단된 때도 기록한다
        if office:
            office.emit("failed", label="실행 중단")
        raise
    finally:
        if office:
            office.close()
    DEMO.mkdir(parents=True, exist_ok=True)
    (DEMO / f"{time.strftime('%m%d_%H%M%S')}.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def follow(question: str, office) -> dict:
    with st.status("① 코디네이터가 과제를 나누는 중", expanded=True) as status:
        area, out = st.empty(), {}
        for out in g.stream_team(question, office):
            left = len(out["todo"]) - sum(c["round"] == out["round"] for c in out["cards"])
            if left > 0:
                now = f"② 워커 {left}명이 {'동시에 ' if left > 1 else ''}일하는 중 ({out['round']}바퀴)"
            elif out["cards"]:
                now = "③ 코디네이터가 점검하는 중" if out["todo"] else "④ 코디네이터가 종합하는 중"
            else:
                now = "① 코디네이터가 과제를 나누는 중"
            status.update(label=now, expanded=True)   # expanded 를 빼면 접힌다
            with area.container():
                show_plan(out)
        status.update(label="끝났습니다", state="complete")
    return out


def show_compare():
    path = g.ROOT / "output" / "compare.json"
    if not path.exists():
        st.info("compare.py 를 실행하면 비교 결과가 여기에 나옵니다.")
        return
    d = json.loads(path.read_text(encoding="utf-8"))
    st.caption(f"팀과 단일 에이전트 모두 {d['model']}. 단일 에이전트의 검색 예산은 같은 회차의 팀이 실제로 쓴 횟수입니다. 입력마다 평균입니다.")
    keys = ["찬반 모두 있는 주장(%)", "원문에 있는 인용문(%)", "출처 도메인 수", "토큰", "시간(초)"]
    rows = []
    for name in dict.fromkeys(r["input"] for r in d["rows"]):
        runs = [r for r in d["rows"] if r["input"] == name]
        for side, label in (("team", "팀"), ("single", "단일")):
            row = {"입력": name, "방식": label}
            for k in keys:
                v = [r[side][k] for r in runs if r[side][k] is not None]
                row[k] = f"{int(sum(v) / len(v) + 0.5):,}" if v and k != "출처 도메인 수" else f"{sum(v) / len(v):.1f}" if v else "없음"
            rows.append(row)
    st.table(rows)


def start(question: str):
    st.session_state.running = question.strip()


st.set_page_config(page_title="AI 초격차 시대의 권력·계급 재편과 한국 및 개인의 생존 전략", page_icon="🔎", layout="wide")
st.html("<style>h1 {font-size: 2.1rem !important; word-break: keep-all}</style>")   # 긴 제목이 단어 중간에서 끊기지 않게 한다
st.title("AI 초격차 시대의 권력·계급 재편과 한국 및 개인의 생존 전략")
st.caption("AI에 대한 경고와 전망을 주장으로 나누고, 워커들이 동시에 찬반 근거를 찾아 판정합니다.")
busy = bool(st.session_state.get("running"))

with st.sidebar:
    st.header("새로 실행")
    pick = st.selectbox("준비한 질문", INPUTS, format_func=lambda i: i["input"], disabled=busy)
    own = st.text_area("직접 입력", placeholder="비워 두면 위에서 고른 질문을 씁니다", max_chars=500, disabled=busy)
    st.button("팀 실행", type="primary", width="stretch", disabled=busy, on_click=start, args=(own.strip() or pick["input"],))
    st.caption(f"1분쯤 걸리고 API 비용이 듭니다. 워커는 최대 {g.MAX_TASKS + g.MAX_EXTRA}명, 검색은 워커마다 최대 {g.SEARCH_BUDGET}번입니다.")
    st.divider()
    st.header("저장된 실행 보기")
    runs = saved()
    name = st.selectbox("실행 기록", list(runs), index=None, placeholder="고르세요", disabled=busy, key="record")
    if st.button("불러오기", width="stretch", disabled=busy or not name):
        st.session_state.out = json.loads(runs[name].read_text(encoding="utf-8"))
        st.toast("'팀 실행' 탭에 불러왔습니다")

if busy:
    try:
        st.session_state.out = run_live(st.session_state.running)
        st.session_state.pop("error", None)
    except Exception as e:
        st.session_state.error = f"{type(e).__name__}: {str(e)[:300]}"
    st.session_state.running = ""
    st.rerun()

if st.session_state.get("error"):
    st.error("실행하지 못했습니다. " + esc(st.session_state.pop("error")))

tab_run, tab_compare = st.tabs(["팀 실행", "단일 에이전트와 비교"])
with tab_run:
    if out := st.session_state.get("out"):
        st.subheader(esc(out["question"]))
        if OFFICE and st.toggle("🏢 픽셀 오피스로 다시 보기", key="replay", help="저장된 기록을 재생합니다. API를 다시 부르지 않습니다."):
            st.iframe(office_view.replay_html(out), height=office_view.HEIGHT)
        result, process = st.columns([1, 1], gap="large")
        with result:
            show_result(out)
        with process:
            st.subheader("팀이 일한 과정")
            show_process(out)
        show_workers(out)
    else:
        st.info("왼쪽에서 질문을 골라 '팀 실행'을 누르거나, 저장된 실행을 불러오세요.")
with tab_compare:
    show_compare()
