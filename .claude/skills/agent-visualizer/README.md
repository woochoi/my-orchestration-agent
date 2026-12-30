# Agent Visualizer 1.0 · 리서치 오피스

## macOS 설치

ZIP을 다운로드 폴더에 저장한 뒤 터미널에서 실행한다. 같은 이름이 이미 있으면 기존 파일을 보존하기 위해 설치를 건너뛴다.

```bash
mkdir -p ~/.claude/skills
if [ ! -e ~/.claude/skills/agent-visualizer ]; then
  unzip -n ~/Downloads/agent-visualizer.zip -d ~/.claude/skills
fi
```

개별 프로젝트에서만 쓰려면 위 두 경로의 ~/.claude/skills를 프로젝트 루트의 .claude/skills로 바꾼다. Claude Code를 새로 열고 아래 명령 중 하나를 입력한다.

| 명령 | 용도 |
|---|---|
| /agent-visualizer demo | 설치한 HTML로 85초 모의 실행 보기 |
| /agent-visualizer graph-demo | LangGraph 병렬 실행 예제 |
| /agent-visualizer integrate src/agent.py | Claude Code가 대상 코드를 읽고 기록 모듈 연동 및 테스트 |
| /agent-visualizer replay .agent-runs/파일명.jsonl | 저장된 실행을 다시 보기 |
| /agent-visualizer verify | 로컬 회귀 테스트 |

## 터미널에서 직접 실행

```bash
cd ~/.claude/skills/agent-visualizer
open scripts/office.html
python3 scripts/demo.py
```

Python 3.10 이상 권장. 두 번째 데모는 표준 라이브러리 ThreadPoolExecutor를 사용한다. Enter로 서버 종료. LangGraph가 설치된 가상환경에서는 다음처럼 실행한다.

```bash
python3 scripts/demo.py --graph
python3 scripts/test_office.py
```

LangGraph 예제는 Send로 동일 노드를 5회 실행한다. 검색과 원고는 모의 작업이며 API 키가 필요 없다. 85초 내장 데모와 실제 Python 실행은 별도 기록이다. --headless는 브라우저와 종료 대기 없이 실행을 마친다.

## 실제 프로젝트 연동 원리

scripts/agent_visualizer.py와 scripts/office.html을 나란히 복사한다. 아래는 단일 실행의 연결 예시다. 기존 함수와 입력 키에 맞게 변경한다.

```python
from agent_visualizer import Office

office = Office()  # 그래프 호출마다 새로 생성

def researcher(state):
    # 병렬 작업마다 서로 다른 ID를 준다.
    with office.task(f"리서처 {state['index']}", "자료 조사") as progress:
        results = []
        for n, query in enumerate(state["queries"], start=1):
            progress("검색 요청", searches=n)
            results.append(search(query))
        progress("원고 작성")
        draft = write_draft(results)
        progress(chars=len(draft))
        return {"drafts": [draft]}

# 위 researcher를 기존 그래프에 등록하고 컴파일한 뒤 호출한다.
try:
    result = graph.invoke(inputs)
    office.emit("finish", label="보고서 완성", chars=len(result["report"]))
except Exception:
    office.emit("failed", label="실행 중단")
    raise
finally:
    print(office.path)
    office.close()
```

검색이 create_agent 내부에서 실행된다면 실제 도구 호출부 또는 콜백에서 횟수를 집계한다. 노드 호출 수로 추정하지 않는다. async 함수에서도 일반 with 블록 안에서 await할 수 있다. 공용 서버에서 전역 Office를 공유하지 않는다. 실행마다 독립된 파일과 로컬 서버를 사용한다.

## 웹 앱 안에 넣기

별도 창 대신 기존 페이지의 iframe에 넣을 수 있다. 제목과 상단 버튼이 숨겨지고 화면이 iframe 높이에 맞춰진다. 아래는 Streamlit 예시다(1.69에서 확인).

```python
# 실시간: 주소 끝에 #embed 를 붙인다. 실행이 끝나면 close 한다.
office = Office(open_browser=False)
st.iframe(office.url + "#embed", height=620)

# 다시 보기: 기록을 window.OFFICE_ROWS 에 넣는다. < 를 바꿔야 기록 속 글자가 태그로 실행되지 않는다.
rows = [json.loads(line) for line in office.path.read_text(encoding="utf-8").splitlines()]
data = json.dumps(rows, ensure_ascii=False).replace("<", "\\u003c")
page = Path("office.html").read_text(encoding="utf-8")
st.iframe(page.replace("<script>", f"<script>window.OFFICE_ROWS={data}</script>\n<script>", 1), height=620)
```

실시간 화면은 앱을 실행한 컴퓨터의 브라우저에서만 보인다. 다시 보기는 어디서나 된다.

## 이미지

캐릭터와 가구는 [Pixel Agents](https://github.com/pixel-agents-hq/pixel-agents)(MIT)의 그림이며 office.html 안에 들어 있다. 원본과 출처, 라이선스는 assets/에 있다. 공유할 때 assets/LICENSE와 office.html 맨 위의 고지를 함께 둔다.

## Colab

agent_visualizer.py를 노트북 작업 폴더에 업로드한다. Office(live=False)로 생성하면 HTML이나 로컬 서버가 필요 없다. 위와 같이 업무를 기록한 뒤 아래 셀로 내보낸다.

```python
from google.colab import files
files.download(str(office.path))
```

맥에서 office.html을 열고 ‘기록 열기’로 JSONL을 고른다. 재생 중 타임라인을 움직이면 정지한다. ‘재생’으로 이어 보거나 ‘처음’으로 돌아간다. 실시간 화면에서 과거를 보는 중에는 ‘실시간’으로 복귀한다.

## 기록과 제한

- 시작부터 경과한 초(t), 이벤트(kind), 역할(agent), 짧은 설명(label), 선택적인 검색 횟수(searches)와 글자 수(chars)를 한 줄에 하나씩 저장한다. 이동 애니메이션은 이벤트 사이를 시각적으로 보간한다.
- 원문은 수집하지 않는다. 직접 넣은 역할명과 설명은 평문으로 저장되므로 민감한 값을 넣지 않는다. .agent-runs/를 버전 관리에서 제외한다.
- 로컬 127.0.0.1의 임의 포트에서 0.3초마다 한 실행의 파일을 조회한다. 마지막에 바로 종료하면 ‘기록 열기’로 최종 파일을 확인한다. 짧은 교육용 실행에 적합하다. 로그 화면은 최근 150건, 파일 가져오기는 역할 80개까지다.
- 별도 계측 없이 다른 프로세스에 연결하지 않는다. 과거 실행은 JSONL이 있어야 재생된다. 종료된 서버는 다시 연결되지 않는다.
- 참고 자료 [Claude Code Skills](https://code.claude.com/docs/en/skills) · [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview)
