"""Parallel demo with optional real LangGraph routing. No LLM calls."""
from agent_visualizer import Office
import argparse, time, operator
from concurrent.futures import ThreadPoolExecutor
from typing import Annotated, TypedDict

class State(TypedDict):
    drafts: Annotated[list[str], operator.add]

def run(office, graph=False, speed=1):
    def wait(s): time.sleep(s/speed)
    def research(job):
        i=job["i"]
        with office.task(f"리서처 {i+1}",["그래프 구조","도구 호출","협업 방식","선택 기준","실행 환경"][i]) as update:
            for n in range(1,4):
                wait([1.2,0.8,1.5,1.1,0.7][i])
                update("모의 검색",searches=n)
            update("원고 작성")
            wait(1)
            draft=("조사 결과 "+str(i+1)+"\n")*(i+8)
            update(chars=len(draft))
            return {"drafts":[draft]}
    def plan(state):
        office.emit("plan",label="조사 주제 5개 배정")
        wait(1)
        return {"drafts":[]}
    def finish(state):
        office.emit("review",label="원고 점검 및 종합")
        wait(1)
        office.emit("finish",label="보고서 완성",chars=len("".join(state["drafts"])))
        return {}
    jobs=[dict(i=i) for i in range(5)]
    if graph:
        from langgraph.graph import StateGraph, START, END
        from langgraph.types import Send
        b=StateGraph(State)
        for fn in (plan,research,finish): b.add_node(fn)
        b.add_edge(START,"plan")
        b.add_conditional_edges("plan",lambda s:[Send("research",j) for j in jobs])
        b.add_edge("research","finish")
        b.add_edge("finish",END)
        return b.compile().invoke({"drafts":[]})
    state=plan({})
    with ThreadPoolExecutor(5) as pool:
        for result in pool.map(research,jobs): state["drafts"]+=result["drafts"]
    finish(state)
    return state

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--graph",action="store_true")
    p.add_argument("--headless",action="store_true")
    args=p.parse_args()
    office=Office(open_browser=not args.headless)
    try:
        run(office,args.graph)
        print(office.path,flush=True)
        if not args.headless: input("다시보기를 마치면 Enter로 서버 종료 ")
    finally: office.close()
