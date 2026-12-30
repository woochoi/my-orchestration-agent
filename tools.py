"""워커의 도구: 웹 검색과 영상 자막 읽기. 받은 본문은 artifact 로 남겨 코드가 인용문을 확인할 때 쓴다."""
import os
import re
import subprocess
import threading
import time
from pathlib import Path

from exa_py import Exa
from langchain_core.tools import tool

ROOT = Path(__file__).parent
CACHE = ROOT / "data" / "transcripts"   # 자막 전문은 저장소에 올리지 않는다 (.gitignore)
BRIEF = (ROOT / "data" / "coordinator_brief.md").read_text(encoding="utf-8")
# 기획은 영상 목록을 뺀 브리프로 한다. 목록을 먼저 보면 영상에 나온 주제로 과제가 쏠린다
_a, _b = BRIEF.index("## 영상 자료"), BRIEF.index("## 지켜야 할 선")
OUTLINE, VIDEO_LIST = BRIEF[:_a] + BRIEF[_b:], BRIEF[_a:_b].strip()
VIDEOS = {int(n): url for n, url in re.findall(r"\[V(\d+)\]\((\S+?)\)", BRIEF)}
VIDEO_NOTES = {int(n): note.strip() for n, note in re.findall(r"^\| \[V(\d+)\]\(\S+?\) \| (.+?) \|", BRIEF, re.M)}
MAX_CHARS = 12_000                      # 자막을 한 번에 넘기는 글자 수의 상한
RESULTS, PAGE_CHARS = 5, 2_500          # 검색 한 번에 받는 문서 수와 문서마다 넘기는 글자 수
_pace, _next = threading.Lock(), 0.0
_lock = threading.Lock()                # summarize 는 동시에 실행하면 캐시 DB 가 잠겨 실패한다


class SearchLimitError(Exception):
    """검색 서비스의 사용 한도나 키 문제. '결과 없음'과 섞이면 판정이 틀어지므로 워커를 실패로 처리한다."""


def load_transcript(video: int) -> str:
    """저장해 둔 자막을 읽는다. 없으면 summarize 로 한 번에 하나씩 받아 저장한다."""
    path = CACHE / f"V{video:02d}.txt"
    with _lock:
        if not path.exists():
            r = subprocess.run(
                ["summarize", VIDEOS[video], "--extract", "--youtube", "web", "--video-mode", "transcript",
                 "--firecrawl", "off", "--plain"],
                capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
            if r.returncode or not r.stdout.strip():
                raise RuntimeError(r.stderr.strip()[:200] or "빈 자막")
            CACHE.mkdir(parents=True, exist_ok=True)
            path.write_text(r.stdout, encoding="utf-8")
        text = path.read_text(encoding="utf-8")
    return re.sub(r"\s+", " ", text.split("Transcript:", 1)[-1]).strip()


def passages(text: str, keywords: str) -> str:
    """긴 자막에서 검색어 주변만 잘라 낸다. 검색어가 없으면 앞부분을 준다."""
    if len(text) <= MAX_CHARS:
        return text
    words = [re.escape(w) for w in keywords.split() if len(w) > 1]
    spans = []
    for m in re.finditer("|".join(words), text, re.I) if words else []:
        a, b = max(0, m.start() - 700), m.end() + 700
        if spans and a <= spans[-1][1]:
            spans[-1][1] = b
        else:
            spans.append([a, b])
    return "\n...\n".join(text[a:b] for a, b in spans)[:MAX_CHARS] or text[:MAX_CHARS]


def exa(query: str) -> list:
    """Exa 로 검색한다. 여러 워커가 함께 써도 초당 10번 제한을 넘지 않게 간격을 두고, 일시적인 오류는 두 번까지 다시 시도한다."""
    global _next
    for wait in (1, 3, None):
        with _pace:
            slot = _next = max(time.monotonic(), _next + 0.125)
        time.sleep(max(0, slot - time.monotonic()))
        try:
            return Exa(os.environ.get("EXA_API_KEY", "")).search(
                query, type="lite", num_results=RESULTS, contents={"highlights": True}, timeout=30).results
        except Exception as e:
            code = re.search(r"status code (\d+)", str(e))
            code = code and code[1]
            if code in ("401", "402", "403") or not os.environ.get("EXA_API_KEY") or (code == "429" and wait is None):
                raise SearchLimitError(f"Exa 검색을 쓸 수 없습니다. 키와 사용 한도를 확인하세요. (오류 {code or '키 없음'})") from None
            if wait is None:
                raise
            time.sleep(wait)


@tool(response_format="content_and_artifact")
def search_web(query: str) -> tuple[str, dict]:
    """웹을 검색해 제목, 주소, 본문 일부를 돌려준다. 검색어는 짧고 구체적으로 쓴다."""
    try:
        rows = [(x.url, x.title, (x.published_date or "모름")[:10], "\n".join(x.highlights or [])[:PAGE_CHARS]) for x in exa(query)]
    except SearchLimitError:
        raise
    except Exception as e:
        return f"검색 실패: {type(e).__name__}", {}
    rows = [r for r in rows if r[3].strip()]
    if not rows:
        return "검색 결과가 없습니다. 검색어를 바꿔 보세요.", {}
    text = "\n\n".join(f"[{title}]\n주소: {url}\n발표일: {date}\n본문: {body}" for url, title, date, body in rows)
    return text, {url: body for url, _, _, body in rows}


@tool(response_format="content_and_artifact")
def read_video(video: int, keywords: str) -> tuple[str, dict]:
    """영상 자막을 읽는다. video 는 영상 번호, keywords 는 찾을 낱말(자막 언어에 맞춰 한국어와 영어를 함께 쓴다)."""
    if video not in VIDEOS:
        return "없는 영상 번호입니다.", {}
    try:
        text = passages(load_transcript(video), keywords)
    except Exception as e:
        return f"자막을 가져오지 못했습니다: {type(e).__name__}", {}
    return f"주소: {VIDEOS[video]}\n자막: {text}", {VIDEOS[video]: text}
