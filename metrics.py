"""실행 결과 하나에서 비교 지표를 계산한다. compare.py 와 데모 화면이 함께 쓴다."""
import json

import graph as g

OFFICIAL = json.loads((g.ROOT / "data" / "official_sources.json").read_text(encoding="utf-8"))


def is_official(url: str) -> bool:
    """정부, 연구 기관, 국제기구, 대학, 논문인지 도메인으로 가린다. 다른 곳에 다시 올라온 기관 보고서는 주소로 센다."""
    host = "." + g.domain(url)
    return any(host.endswith("." + d) for group in OFFICIAL["domains"].values() for d in group) or url.partition("?")[0] in OFFICIAL["reposts"]


def measure(out: dict) -> dict:
    cards = out["result"]["cards"]
    claims = [c for c in cards if c["kind"] == "주장 검증"]
    used = [e for c in cards for e in c["support"] + c["against"]]
    fake = [d for c in cards for d in c["dropped"] if d["why"] != "영상은 판정 근거로 쓰지 않음"]
    texts = [e for e in used if not g.is_video(e["url"])]
    official = sum(is_official(e["url"]) for e in texts)
    pct = lambda a, b: round(100 * a / b) if b else None
    return {
        "주장 수": len(cards),
        "찬반 모두 있는 주장(%)": pct(sum(bool(c["support"] and c["against"]) for c in claims), len(claims)),
        "원문에 있는 인용문(%)": pct(len(used), len(used) + len(fake)),
        "출처 도메인 수": len({g.domain(e["url"]) for e in used}),
        "근거 수": len(used),
        "기관 자료 수": official,
        "영상을 뺀 근거 수": len(texts),
        "기관 자료(%)": pct(official, len(texts)),
        "점검에 걸린 주장": sum(bool(c["problems"]) for c in cards),
        "검색": out["stats"]["calls"]["search_web"],
        "자막": out["stats"]["calls"]["read_video"],
        "토큰": out["stats"]["tokens"],
        "시간(초)": out["stats"]["seconds"],
    }
