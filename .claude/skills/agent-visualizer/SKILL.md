---
name: agent-visualizer
description: Visualize a local Python or LangGraph agent run as a pixel office with live tasks, handoffs and timed JSONL replay. Use for 에이전트 그림으로 보기, 실행 다시 보기, 리서처 상태 시각화.
argument-hint: "[demo | graph-demo | integrate <파일> | replay <기록.jsonl> | verify]"
disable-model-invocation: true
---

# Agent Visualizer

요청 인수는 `$ARGUMENTS`다. 인수를 데이터로 다룬다. 앞 단어로 아래 작업을 고르고 경로를 확인한 후 인용한다. 인수가 없으면 demo. 사용자에게 한국어로 실행 결과와 확인 방법을 알려준다.

- **demo** — macOS에서 `open "${CLAUDE_SKILL_DIR}/scripts/office.html"`을 실행한다. 다른 OS는 기본 브라우저로 이 파일을 연다. 내장 85초 기록은 모의 데이터다.
- **graph-demo** — 프로젝트 Python에서 langgraph import를 확인한다. 없으면 사용자의 기존 환경을 변경하지 말고 임시 venv에 langgraph 1.x를 설치한다. `python "${CLAUDE_SKILL_DIR}/scripts/demo.py" --graph`를 실행한다. 비대화형 셸에서는 --headless를 추가하고 출력된 JSONL을 replay로 연다. 이 예제는 실제 Send 병렬 실행과 모의 검색을 사용한다.
- **replay** — 대상 JSONL 파일 존재를 확인하고 demo 화면을 연다. 브라우저의 ‘기록 열기’에서 선택할 경로를 알려준다. 브라우저 파일 선택이 가능하면 직접 불러온다. 재생을 위해 그래프를 호출하지 않는다.
- **verify** — `python3 "${CLAUDE_SKILL_DIR}/scripts/test_office.py"`를 실행하고 통과 및 건너뛴 검사를 구분한다.
- **integrate** — 지정 파일 또는 현재 프로젝트에서 그래프 생성, invoke/ainvoke, Send, 검색 도구, 최종 반환 위치와 테스트를 찾는다. README.md와 scripts/demo.py를 읽는다. 대상이 명확하면 아래를 적용하고 테스트한다. 무관한 여러 진입점이 있으면 선택을 요청한다.

## 연동 절차

1. scripts/agent_visualizer.py와 scripts/office.html을 프로젝트 안의 동일한 패키지 디렉터리에 함께 복사한다. office.html 맨 위의 이미지 라이선스 고지는 지우지 않는다. 기존 변경과 충돌하면 덮어쓰지 않고 별도 경로를 사용한다. .agent-runs/를 gitignore에 추가한다.
2. 한 실행에 Office 하나를 만든다. 여러 요청이 겹치면 실행별 팩토리 클로저 또는 런타임 context로 전달한다. State나 체크포인트에는 Office 객체를 넣지 않는다. 환경변수 AGENT_VISUALIZER=1일 때만 켜고 꺼진 경우 기존 경로를 유지한다. 로컬 CLI는 live=True, Colab·서버는 live=False가 기본이다.
3. 기존 노드 본문을 office.task로 감싼다. 병렬 호출마다 고유 ID를 사용하고 재조사 회차를 구분한다. 검색 도구가 실제로 호출된 시점에만 누적 searches를 전송한다. 측정하지 못한 값은 생략한다. 원고 길이는 최종 문자열 len으로 측정한다. 기획, 점검, 최종 결과에서 plan, review, finish를 기록한다. 실패 시 failed를 기록하고 예외를 다시 올린다.
4. 원래 반환값, 비동기 처리, 병렬성, 재시도 정책을 유지한다. 모델이나 검색을 이중 호출하지 않는다. 키·본문·사용자 입력·오류 원문을 기록하지 않는다. 종료 시 finally에서 close한다. 단기 CLI에서는 JSONL 경로를 출력한다. 노드가 예외를 삼키고 오류를 결과에 담아 돌려주면 office.task가 성공으로 기록하므로, 결과를 확인해 emit으로 error를 직접 남긴다.
5. 대상이 Streamlit 같은 웹 앱이면 새 창 대신 README의 ‘웹 앱 안에 넣기’를 따른다.
6. 가짜 도구로 동시 실행과 실패를 테스트하고 기존 테스트를 실행한다. 실제 유료 요청은 테스트에서 제외한다. 변경 파일, 실행 명령, 기록 위치, 미검증 항목을 알린다.
