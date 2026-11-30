"""수집·표시 정책.

일본 공식 사이트는 덱 번호, 구성, 장수, 컬렉션 번호의 출처로만 쓴다.
"""

from __future__ import annotations

# 요청과 요청 사이에 최소 이 시간만큼 쉰다.
REQUEST_INTERVAL_SECONDS = 1.0

# 카드 이미지 URL 로 쓸 수 없는 호스트. 덱 페이지 링크(jp_source)와는 구분한다.
JAPANESE_IMAGE_HOSTS: tuple[str, ...] = (
    "pokemon-card.com",
    "pokecahack.com",
)

# 한국판 이미지가 없을 때 화면에 쓰는 문구.
PREPARING_LABEL = "준비 중"

VERIFICATION_LABELS: dict[str, str] = {
    "pending": "검증 전",
    "verified": "검증됨",
    "mismatch": "불일치",
    "source_missing": "미확인",
}
