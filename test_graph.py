"""LLM 과 검색을 부르지 않는 시험. 실행: python test_graph.py"""
import time

import graph as g

SRC = {"https://a.org/1": "Employment fell by 13 percent, the study found.", "https://b.kr/2": "고용은 줄지 않았다고 보고서는 밝혔다.",
       g.VIDEOS[7]: "All of the jobs are going away."}


def ev(url, quote):
    return {"text": "t", "quote": quote, "url": url, "year": 2026}


def card(**kw):
    return {"idx": 0, "title": "t", "claim": "c", "kind": "주장 검증", "verdict": "과장", "reason": "r", "support": [], "against": [],
            "missing": "", "error": "", "round": 1, "dropped": [], "problems": [], "loose_numbers": []} | kw


A, B = ev("https://a.org/1", "fell by 13 percent"), ev("https://b.kr/2", "고용은 줄지 않았다고")


def test_verify():
    assert g.quote_ok("Employment fell … the study found", SRC["https://a.org/1"])
    assert not g.quote_ok("fell by 31 percent", SRC["https://a.org/1"])
    assert not g.quote_ok("…", SRC["https://a.org/1"])
    vid = ev(g.VIDEOS[7], "All of the jobs are going away")
    c = g.verify(card(support=[A, vid, ev("https://x.com", "전혀 다른 곳의 문장입니다"), ev("https://a.org/1", "지어낸 문장입니다 정말로")]), SRC, "주장 검증")
    assert c["support"] == [A] and len(c["dropped"]) == 3
    assert g.verify(card(support=[vid]), SRC, "발언 확인")["support"] == [vid]
    fixed = g.verify(card(support=[ev("https://wrong.org", "fell by 13 percent")]), SRC, "주장 검증")["support"][0]
    assert fixed["url"] == "https://a.org/1" and fixed["given_url"] == "https://wrong.org"   # 인용문이 있는 주소로 바로잡는다


    assert g.verify(card(reason="V07의 자막", support=[A]), SRC, "주장 검증")["reason"] == "참고 영상의 자막"


def test_search_limit():
    """검색 한도 오류를 '결과 없음'으로 넘기지 않고, 일시적인 오류는 다시 시도한다."""
    import types

    import tools
    replies, page = [], types.SimpleNamespace(url="u", title="t", published_date=None, highlights=["본문"])

    class Fake:
        def __init__(self, _):
            pass

        def search(self, *_, **__):
            r = replies.pop(0)
            if isinstance(r, Exception):
                raise r
            return types.SimpleNamespace(results=r)

    saved, key, sleep = tools.Exa, g.os.environ.get("EXA_API_KEY"), time.sleep
    fail = lambda code: ValueError(f"Request failed with status code {code}: x")
    try:
        tools.Exa, time.sleep = Fake, lambda _: None
        g.os.environ["EXA_API_KEY"] = "test"
        for replies[:] in ([fail(402)], [fail(429)] * 3):
            assert raises(tools.SearchLimitError, lambda: tools.search_web.func("q"))
        replies[:] = [fail(429), fail(500), [page]]
        assert tools.search_web.func("q")[1] == {"u": "본문"}
        replies[:] = [[]]
        assert tools.search_web.func("q")[1] == {}
    finally:
        tools.Exa, time.sleep = saved, sleep
        g.os.environ.pop("EXA_API_KEY")
        if key:
            g.os.environ["EXA_API_KEY"] = key


def test_numbers():
    assert g.numbers("V07에서 13퍼센트, 1,222명 [2]") == {"13", "1222"}
    assert g.numbers("30%") - g.backed_numbers([card(support=[A])]) == {"30"}


def test_problems():
    assert not g.problems(card(support=[A], against=[B]))
    assert len(g.problems(card(support=[A]))) == 2                       # 출처 한 곳, 반대 근거와 이유 없음
    assert g.problems(card(verdict="사실 아님", support=[A, B], missing="반대 없음"))
    assert not g.problems(card(verdict="판단 보류"))
    assert g.problems(card(verdict="판단 보류", error="Timeout"))
    assert g.problems(card(kind="발언 확인", verdict="사실"))


def test_final():
    redo_fail = [card(support=[A], against=[B]), card(round=2, error="Timeout", problems=["실패"])]
    assert g.latest(redo_fail)[0]["round"] == 1                          # 다시 맡긴 워커가 실패하면 처음 결과를 쓴다
    first, pick = card(support=[A], problems=["출처 부족"]), lambda *cs: g.latest(list(cs))[0]["round"]
    assert pick(first, card(round=2, problems=["출처 부족", "근거 없음"])) == 1      # 다시 한 결과가 더 많이 걸리면 처음 결과를 쓴다
    assert pick(first, card(round=2, problems=["출처 부족"])) == 1                   # 똑같이 걸리고 근거만 줄어도 처음 결과를 쓴다
    assert pick(first, card(round=2, support=[A], against=[B])) == 2                 # 나아졌으면 다시 한 결과를 쓴다
    assert pick(first, card(round=2, verdict="판단 보류")) == 2                      # 근거가 부족하다고 스스로 밝힌 결과는 통과다
    assert pick(first, card(round=2, support=[B], problems=["출처 부족"])) == 2      # 우열이 없으면 다시 한 결과를 쓴다
    f = g.finalize([card(problems=["출처 부족"])])[0]
    assert f["verdict"] == "판단 보류" and f["changed_from"] == "과장"
    ok = {"answer": "13퍼센트 줄었다 [1].", "strategies": []}
    assert not g.check_final(ok, [card(support=[A])])
    assert len(g.check_final({"answer": "31퍼센트 [2].", "strategies": []}, [card(support=[A])])) == 2
    mine = {"answer": "55세 이상의 효과는 확인되지 않았다 [1].", "strategies": []}
    assert g.check_final(mine, [card(support=[A])]) and not g.check_final(mine, [card(support=[A])], "나는 55살이다")   # 질문에 쓴 수치


def test_settle():
    """'과장' 판정에 '판단 보류'라고 쓴 문장을 잡아 한 번 고치고, 나아지지 않으면 처음 답변을 경고와 함께 쓴다."""
    over, held = card(support=[A]), {**card(support=[A]), "idx": 1, "verdict": "판단 보류"}
    bad = "점유율은 높다.[1] 단정은 판단 보류가 타당합니다. [1]"
    assert len(g.mismatches(bad, [over])) == 1 and "점유율은" not in g.mismatches(bad, [over])[0]
    assert g.mismatches("확실히 늘었다. [2]", [over, held])
    assert not g.mismatches("아직 확인되지 않았다. [2] 앞의 주장은 과장이다. [1] 둘은 갈린다. [1][2]", [over, held])
    saved, calls = g.ask, []
    try:
        for reply, want in (("전부라는 말은 과장입니다. [1]", "전부라는 말은 과장입니다. [1]"), (bad, bad)):
            g.ask = lambda schema, messages: calls.append(1) or schema(answer=reply)
            r = g.settle("q", {"answer": bad, "strategies": []}, [over])
            assert r["answer"] == want and bool(r["warnings"]) == (want == bad)
        assert len(calls) == 2
    finally:
        g.ask = saved


def test_flow(gap=True, found=None):
    """걸린 과제만 다시 맡기고, 새 과제와 합쳐 상한을 넘지 않으며, 워커가 동시에 도는지 본다."""
    task = {"title": "t", "kind": "주장 검증", "claim": "c", "brief": "b", "exclude": "", "videos": []}
    runs = []

    def plan(state):
        return {"tasks": [task] * 4, "todo": [0, 1, 2, 3], "round": 1, "wants_strategy": False}

    def worker(state):
        runs.append((state["idx"], state["round"], bool(state["fix"])))
        time.sleep(0.3)
        bad = state["idx"] == 1
        return {"cards": [card(idx=state["idx"], round=state["round"], support=[A], against=[B], problems=["걸림"] if bad else [])]}

    class Fake:
        def with_structured_output(self, schema):
            self.schema = schema
            return self

        def invoke(self, _):
            if self.schema is g.Links:
                return g.Links(links=[g.Link(task=1, videos=[7, 99])])
            if self.schema is g.Review:
                return g.Review(checks=[g.Check(question="q", answered_by=[] if gap else [1])], reason="r",
                                findings=[g.Finding(card=found, what="w", effect="e")] if found else [], tasks=[g.Task(**task)] * 5)
            return g.Final(answer="답 [1]", strategies=[])

    saved = g.plan, g.worker, g.llm
    g.plan, g.worker, g.llm = plan, worker, lambda _: Fake()
    try:
        t0 = time.time()
        out = g.build_graph().invoke(g.initial("q"))
        took = time.time() - t0
    finally:
        g.plan, g.worker, g.llm = saved
    more = gap or found == 1
    assert sorted(r for r in runs if r[1] == 2) == [(1, 2, True)] + [(4, 2, False)] * more
    assert len(out["cards"]) == 5 + more and len(out["result"]["cards"]) == 4 + more
    assert not more or out["tasks"][4]["videos"] == [7]                  # 새 과제에도 있는 영상만 붙인다
    assert out["result"]["cards"][1]["verdict"] == "판단 보류"
    assert took < 1.2, took                                              # 차례로 돌면 1.8초가 넘는다


def test_fallback():
    """한도 오류에만 Claude 로 바꾸고, 바꾼 뒤에는 OpenAI 를 다시 부르지 않는다."""
    import httpx2 as httpx
    from openai import APITimeoutError, RateLimitError
    req = httpx.Request("POST", "http://test")
    calls = []

    def fail(e):
        def run():
            calls.append("openai")
            raise e
        return run

    limit = fail(RateLimitError("spend limit", response=httpx.Response(429, request=req), body=None))
    key = g.os.environ.get("ANTHROPIC_API_KEY")
    saved = g.switched, g.FALLBACK
    try:
        g.os.environ["ANTHROPIC_API_KEY"] = "test"
        g.switched, g.FALLBACK = False, True
        wrong = lambda: g.with_fallback(fail(APITimeoutError(req)), lambda: "claude")
        assert raises(APITimeoutError, wrong) and not g.switched          # 다른 오류는 그대로 올린다
        calls.clear()
        assert [g.with_fallback(limit, lambda: "claude") for _ in range(2)] == ["claude"] * 2
        assert calls == ["openai"]
        g.switched, g.FALLBACK = False, False                             # 비교할 때는 바꾸지 않는다
        assert raises(RateLimitError, lambda: g.with_fallback(limit, lambda: "claude"))
        g.FALLBACK = True
        del g.os.environ["ANTHROPIC_API_KEY"]                             # Claude 키가 없으면 원래 오류를 보여 준다
        assert raises(RateLimitError, lambda: g.with_fallback(limit, lambda: "claude"))
    finally:
        g.switched, g.FALLBACK = saved
        if key:
            g.os.environ["ANTHROPIC_API_KEY"] = key


def raises(kind, f) -> bool:
    try:
        f()
    except kind:
        return True
    return False


def test_flow_all_answered():
    """질문에 모두 답했으면 점검이 과제를 내놓아도 더하지 않는다."""
    test_flow(gap=False)


def test_flow_finding():
    """질문에 모두 답했어도 새 발견이 있으면 과제를 더한다. 없는 주장에서 나왔다는 발견은 받지 않는다."""
    test_flow(gap=False, found=1)
    test_flow(gap=False, found=9)


def test_office():
    """워커의 시작, 검색, 전달, 실패가 오피스 기록에 남는다. 검색은 상한 안에서 실제로 실행된 것만 센다."""
    import tempfile

    from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
    from langchain_core.messages import AIMessage
    from langchain_core.tools import tool

    import office_view

    class Model(GenericFakeChatModel):
        def bind_tools(self, *_, **__):
            return self

    @tool(response_format="content_and_artifact")
    def search_web(query: str) -> tuple[str, dict]:
        """검색"""
        return "본문", {}

    def replies():
        call = lambda name, args, i: {"name": name, "args": args, "id": str(i)}
        yield AIMessage("", tool_calls=[call("search_web", {"query": "q"}, i) for i in range(3)])
        yield AIMessage("", tool_calls=[call("search_web", {"query": "q"}, i) for i in range(3, 6)])   # 상한 4를 넘는다
        yield AIMessage("", tool_calls=[call("Card", {"verdict": "판단 보류", "reason": "r", "support": [], "against": [], "missing": "m", "leads": ""}, 9)])

    def broken(_):
        raise TimeoutError("비밀 값")

    task = {"title": "제목", "kind": "주장 검증", "claim": "c", "brief": "b", "exclude": "", "videos": []}
    state = {"question": "q", "idx": 0, "task": task, "others": [], "fix": "", "previous": None, "round": 1}
    saved = g.llm, g.search_web
    try:
        with tempfile.TemporaryDirectory() as d:
            office = office_view.Office(d, live=False)
            g.search_web, g.llm = search_web, lambda _: Model(messages=replies())
            card_ = g.watched_worker(office)(state)["cards"][0]
            g.llm = broken
            g.watched_worker(office)({**state, "idx": 1})
            text = office.path.read_text(encoding="utf-8")
            rows = office_view.read(office.path)
    finally:
        g.llm, g.search_web = saved
    one = [r for r in rows if r["agent"] == "워커 1"]
    assert not card_["error"], card_["error"]
    assert [r["kind"] for r in one] == ["start"] + ["work"] * card_["calls"]["search_web"] + ["deliver"]
    assert one[-1]["searches"] == card_["calls"]["search_web"] <= g.SEARCH_BUDGET
    assert [(r["kind"], r["label"]) for r in rows if r["agent"] == "워커 2"] == [("start", "제목"), ("error", "TimeoutError")]
    assert "비밀 값" not in text


def test_office_replay():
    """오피스를 연동하기 전에 저장한 실행도 다시 볼 수 있고, 제목의 태그가 화면에서 실행되지 않는다."""
    import office_view
    c = lambda **kw: card(calls={"search_web": 2}, start=10, end=20) | kw
    out = {"cards": [c(), c(round=2, start=22, end=30), c(idx=1, title="</script><b>")], "result": {"answer": "답변"},
           "spans": [{"name": "plan", "start": 5, "end": 10}, {"name": "review", "start": 20, "end": 22},
                     {"name": "review", "start": 30, "end": 30}, {"name": "synthesize", "start": 30, "end": 35}]}
    rows = office_view.rows(out)
    assert [r["t"] for r in rows] == sorted(r["t"] for r in rows) and rows[0]["t"] == 0 and rows[-1]["kind"] == "finish"
    assert {r["agent"] for r in rows if r["agent"]} == {"워커 1", "워커 1 · 재조사", "워커 2"}
    assert "추가 조사 1건 배정" in [r["label"] for r in rows]
    assert "</script><b>" not in office_view.replay_html(out)


def test_office_copy():
    """프로젝트에 복사한 오피스 파일이 스킬의 원본과 같다. 스킬만 고치고 복사를 잊은 때를 잡는다."""
    skill = g.ROOT / ".claude" / "skills" / "agent-visualizer" / "scripts"
    for name in ("agent_visualizer.py", "office.html"):
        assert not skill.exists() or (skill / name).read_bytes() == (g.ROOT / name).read_bytes(), name


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("통과", name)
