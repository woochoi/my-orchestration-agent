"""비교 대상: 같은 모델, 도구, 호출 예산을 받은 에이전트 하나가 나누기부터 답변까지 혼자 한다."""
import time
from typing import Literal

from langchain.agents import create_agent
from langchain.agents.middleware import ToolCallLimitMiddleware
from langchain.agents.structured_output import ToolStrategy
from langchain_core.callbacks import get_usage_metadata_callback
from pydantic import Field

import graph as g

MAX_CLAIMS = g.MAX_TASKS + g.MAX_EXTRA   # 팀이 다룰 수 있는 주장 수와 같다


class SoloCard(g.Card):
    title: str = Field(description="주장 제목")
    kind: Literal["주장 검증", "발언 확인"] = Field(description="누가 무슨 말을 했는지 확인할 때만 '발언 확인'")
    claim: str = Field(description="판정할 주장 한 문장")
    leads: str = Field(description="조사하다 발견했지만 확인하지 못한, 답을 바꿀 만한 내용. 없으면 빈 문자열")


class Solo(g.Final):
    checks: list[str] = Field(description="입력이 묻거나 전제한 것을 따로 판정할 수 있는 질문으로 하나씩 적은 목록. 검색하기 전에 정한다")
    cards: list[SoloCard] = Field(description="검증한 주장. 순서가 주장 번호이며 1부터 센다")


PROMPT = """너는 AI에 대한 경고와 전망을 검증하는 에이전트다. 사용자 입력에 답하는 데 필요한 주장을 직접 고르고, 하나씩 검증한 뒤 답한다.
- 주장은 1개 이상 {claims}개 이하다. {claims}개는 상한일 뿐 목표가 아니다.
- 답을 내기 전에 빠진 주장, 한쪽 근거만 있는 주장, 출처가 한 곳뿐인 주장이 없는지 스스로 점검한다.
- 조사하다가 답을 바꿀 만한 새 내용을 발견하면 주장을 더해 검증한다.

[주장을 고르는 규칙]
{claim_rules}

{split_rules}

[검증 규칙]
{worker_rules}

[답변 규칙]
{final_rules}

{brief}"""


def solo_prompt(search: int, video: int) -> str:
    """팀이 쓰는 규칙을 그대로 쓰고, 혼자 일하는 데 맞지 않는 줄만 바꾼다."""
    rules = g.WORKER_PROMPT.split("\n")[2:]   # 역할과 호출 상한 줄은 아래에서 다시 쓴다
    return PROMPT.format(
        claims=MAX_CLAIMS, claim_rules=g.CLAIM_RULES.rsplit("\n", 1)[0],
        split_rules=(g.SPLIT_RULES.replace("질문마다 과제를 하나씩 만든다", "질문마다 주장을 하나씩 검증한다")
                     .replace("워커는 브리프를 보지 못하므로 claim 에", "claim 에").replace(" 대상이 추정이면 brief 에 추정이라고 적는다.", "")),
        worker_rules="\n".join([f"- search_web 은 모두 합쳐 최대 {search}번, read_video 는 최대 {video}번 쓸 수 있다."] + rules),
        final_rules=g.FINAL_PROMPT.split("\n", 1)[1].replace(
            "{strategy}", "사용자가 무엇을 준비하거나 해야 하는지 물었을 때만 만든다. 묻지 않았으면 빈 목록으로 둔다. " + g.STRATEGY_RULES),
        brief=g.BRIEF)


def run_single(question: str, search: int, video: int, model: str = g.LEAD_MODEL) -> dict:
    t0 = time.time()
    agent = create_agent(
        g.llm(model), tools=[g.search_web, g.read_video], system_prompt=solo_prompt(search, video),
        response_format=ToolStrategy(Solo),
        middleware=[ToolCallLimitMiddleware(tool_name="search_web", run_limit=search),
                    ToolCallLimitMiddleware(tool_name="read_video", run_limit=video)])
    with get_usage_metadata_callback() as cb:
        r = agent.invoke({"messages": [{"role": "user", "content": question}]}, {"recursion_limit": 300})
        calls, sources = g.tool_trace(r["messages"])
        solo = r["structured_response"].model_dump()

        # 팀과 같은 코드로 근거를 확인하고 판정과 답변을 정리한다
        cards = []
        for i, c in enumerate(solo["cards"][:MAX_CLAIMS]):
            c = g.verify(c, sources, c["kind"]) | {"idx": i, "round": 1, "error": ""}
            cards.append(g.check_card(c))
        result = g.settle(question, solo, g.finalize(cards))
    return {"question": question, "result": result,
            "stats": {"tokens": sum(u["total_tokens"] for u in cb.usage_metadata.values()),
                      "seconds": round(time.time() - t0, 1), "calls": calls,
                      "budget": {"search_web": search, "read_video": video}, "models": {"single": model, "used": sorted(cb.usage_metadata)}}}
