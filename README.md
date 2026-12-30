# AI 경고와 전망을 검증하는 에이전트 팀

"AI가 권력과 계급을 다시 짠다"는 경고는 어디까지 사실일까? 질문을 넣으면 코디네이터가 확인할 주장으로 나누고, 워커들이 동시에 찬반 근거를 찾아 판정한다. 결과는 **답변, 주장 검증표, 전략 카드**로 나온다.

LangGraph로 만든 오케스트레이터-워커 구조다. 모두의연구소 과제 "[오케스트레이션] 나만의 에이전트 팀 만들기"의 결과물이며, 설계 이유와 비교 결과, 회고는 **[REPORT.md](REPORT.md)** 에 있다.

![질문에 대한 답변과 팀이 일한 과정](output/screenshots/2_result.jpg)

## 하는 일

```mermaid
flowchart TD
    Q([질문]) --> P["① 기획<br/>주장으로 나눔"]
    P -->|"Send"| W["② 워커 1~6명<br/>동시에 찬반 근거 조사"]
    W --> R["③ 점검<br/>코드 + 코디네이터"]
    R -->|"부족하면 한 번 더 (최대 2개)"| W
    R --> S["④ 종합"]
    S --> O([답변 · 검증표 · 전략 카드])
```

- **워커 수는 질문에 따라 달라진다.** 코디네이터가 1~6개에서 정한다.
- **판정은 네 가지다.** `사실`, `과장`, `사실 아님`, `판단 보류`.
- **지어낸 인용문은 코드가 버린다.** 워커가 실제로 받은 본문에 없는 인용문은 근거에서 뺀다.
- **비용에 상한이 있다.** 워커는 최대 8명, 검색은 워커마다 최대 4번이다.
- **OpenAI 한도에 걸리면 Claude로 이어서 처리한다.** `ANTHROPIC_API_KEY`가 있을 때만 동작한다.

## 시작하기

Python 3.14에서 확인했다. [OpenAI](https://platform.openai.com/api-keys)와 [Exa](https://dashboard.exa.ai/api-keys)의 API 키가 필요하다.

```bash
git clone https://github.com/woochoi/my-orchestration-agent.git
cd my-orchestration-agent
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

`.env`에 키를 채운 뒤 데모 화면을 연다.

```bash
streamlit run app.py
```

브라우저에서 http://localhost:8501 이 열린다. 왼쪽에서 질문을 고르거나 직접 써서 **팀 실행**을 누른다. 한 번에 1분쯤 걸리고 API 비용이 든다.

**키가 없어도 둘러볼 수 있다.** 왼쪽 아래 "저장된 실행 보기"에서 기록을 불러오면 API를 부르지 않고 결과를 볼 수 있다.

## 화면

| 워커가 일하는 픽셀 오피스 | 단일 에이전트와 비교 |
|---|---|
| ![픽셀 오피스](output/screenshots/8_office_extra.jpg) | ![비교 화면](output/screenshots/7_compare.jpg) |

### 내 질문을 단일 에이전트와 비교하기

1. 팀 실행이 끝나면(또는 저장된 실행을 불러오면) 질문 바로 아래의 **같은 질문을 단일 에이전트에게도 시키기**를 누른다.
2. 1분쯤 지나면 **단일 에이전트와 비교** 탭이 열리고, 맨 위 "이번 질문 비교"에 지표와 두 답변이 나란히 나온다.

누를 때 한 번만 API 비용이 들고, 결과는 `output/demo/single/`에 저장된다. 그 아래의 "미리 돌려 둔 실험"은 아래 표의 근거가 된 기록이라 새 질문을 실행해도 바뀌지 않는다.

![질문 하나를 팀과 단일 에이전트로 비교한 화면](output/screenshots/9_pair.jpg)

> 실행 기록에는 입력한 질문이 그대로 남는다. 개인적인 내용을 넣었다면 `output/demo/`를 커밋하지 않도록 주의한다.

## 팀이 단일 에이전트보다 나을까?

같은 모델과 도구로 질문 4개를 두 번씩 돌린 평균이다.

| 지표 | 팀 | 단일 |
|---|---:|---:|
| 찬반 근거가 모두 있는 주장 | **100%** | 80% |
| 원문에 있는 인용문 | **96%** | 92% |
| 출처 도메인 수 | **12** | 6.2 |
| 기관 자료의 비율 | 78% | **95%** |
| 토큰 | 81,260 | **43,120** |
| 걸린 시간 | 78초 | **46초** |

**여러 분야를 넓게 확인하는 질문에서는 팀이 나았고, 좁은 질문에서는 단일 에이전트로 충분했다.** 질문마다 두 번뿐이라 작은 차이는 우연일 수 있다. 질문별 판단은 [REPORT.md 4절](REPORT.md#4-비교-결과)에 있다.

## 다른 명령

| 명령 | 하는 일 | API 비용 |
|---|---|---|
| `python graph.py korea` | 화면 없이 팀을 실행한다. 입력 id 대신 질문을 직접 써도 된다 | 있음 |
| `python compare.py` | 팀과 단일을 비교한다. 저장된 결과가 있으면 다시 쓴다 | 새로 돌릴 때만 |
| `python check_plan.py` | 기획 노드가 질문을 어떻게 나누는지만 본다 | 있음 |
| `python test_graph.py` | 모델과 검색을 부르지 않는 테스트 | 없음 |

입력 id는 `full`, `korea`, `junior_dev`, `single_claim`이다. ([data/inputs.json](data/inputs.json))

## 설정

`.env`나 환경 변수로 정한다.

| 이름 | 기본값 | 뜻 |
|---|---|---|
| `OPENAI_API_KEY` | | 필수 |
| `EXA_API_KEY` | | 필수. 웹 검색 |
| `ANTHROPIC_API_KEY` | | 선택. OpenAI 한도에 걸렸을 때 쓴다 |
| `LEAD_MODEL` | `gpt-5.6-terra` | 코디네이터 모델 |
| `WORKER_MODEL` | `gpt-5.6-luna` | 워커 모델 |
| `AGENT_VISUALIZER` | `1` | `0`이면 픽셀 오피스를 끈다 |

영상을 확인하는 질문에서 유튜브 자막을 새로 받으려면 `summarize` CLI가 필요하다. 자막 전문은 저장소에 없으며, 나머지 기능은 없어도 동작한다.

## 파일

| 경로 | 내용 |
|---|---|
| [graph.py](graph.py) | 기획, 워커, 점검, 종합 노드 |
| [tools.py](tools.py) | 웹 검색과 영상 자막 읽기 |
| [baseline.py](baseline.py), [compare.py](compare.py) | 단일 에이전트와 비교 |
| [metrics.py](metrics.py) | 비교 지표 계산 |
| [app.py](app.py) | 데모 화면 |
| [office_view.py](office_view.py), [agent_visualizer.py](agent_visualizer.py), [office.html](office.html) | 픽셀 오피스 |
| [data/](data/) | 입력, 코디네이터용 브리프, 비교 판단 |
| [docs/](docs/) | [분업 설계](docs/division.md)와 [비교 메모](docs/compare_notes.md) |
| [output/](output/) | 실행 기록과 결과물, 화면 캡처 |
