"""저장용 Pydantic 모델.

필드 구성은 docs/principles.md 의 v1 계획을 따른다.
미검증 값의 verification_status 와 image_permission 은 pending 이다.
"""

from __future__ import annotations

import re
from datetime import datetime
from enum import StrEnum
from typing import Annotated, Self
from urllib.parse import urlparse

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from ptcg101.policy import JAPANESE_IMAGE_HOSTS

DECK_NO_PATTERN = r"^(00[1-9]|0[1-9][0-9]|100|101)$"
CARD_ID_PATTERN = r"^MC-(?:[0-9]{3}|[A-Z]{3})(?:-[A-Za-z0-9]+)?$"
COLLECTION_NO_PATTERN = r"^[0-9]{1,4}/[0-9]{1,4}$"
_KANA_RE = re.compile(r"[\u3040-\u30ff\uff66-\uff9d]")
_HANGUL_RE = re.compile(r"[가-힣]")
_IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif")

DeckNo = Annotated[
    str,
    Field(
        strict=True,
        pattern=DECK_NO_PATTERN,
        description="3자리 덱 번호. 예: 019",
    ),
]
CardId = Annotated[
    str,
    Field(
        strict=True,
        pattern=CARD_ID_PATTERN,
        description="카드 식별자. 예: MC-562, MC-085-Alumi, MC-PSY.",
    ),
]


class VerificationStatus(StrEnum):
    """데이터 검증 상태. 아직 확인하지 않은 값은 pending 이다."""

    PENDING = "pending"
    VERIFIED = "verified"
    MISMATCH = "mismatch"
    SOURCE_MISSING = "source_missing"


class ImagePermission(StrEnum):
    """이미지 이용 상태. 확인 전에는 pending 이며 URL 을 두지 않는다."""

    PENDING = "pending"
    OFFICIAL = "official"
    GRANTED = "granted"
    DENIED = "denied"


class CardCategory(StrEnum):
    """화면 분류는 한국어다. energy는 기본 에너지로 확인된 수집값이다."""

    POKEMON = "포켓몬"
    TRAINER = "트레이너스"
    ENERGY = "에너지"
    ENERGY_CODE = "energy"


class CollectionNoBasis(StrEnum):
    """컬렉션 번호를 정한 근거. id-rule 은 카드면 확인이 아니다."""

    FACE = "face"
    ID_RULE = "id-rule"
    NONE = "none"


# docs/jp-decks.md 에서 카드면의 분수 번호를 읽은 표본.
# 기본 에너지 FIR·PSY 는 번호가 없어 여기 넣지 않는다. 그 근거는 none 이다.
FACE_COLLECTION_CARD_IDS = frozenset(
    {
        "MC-001",
        "MC-085",
        "MC-085-Alumi",
        "MC-562",
        "MC-643",
        "MC-643-Alumi",
        "MC-651",
        "MC-742",
        "MC-743-YWG135N",
        "MC-750-YWG135N",
        "MC-765-K254",
    }
)


def collection_no_basis_for(card_id: str, collection_no: str | None) -> CollectionNoBasis:
    """번호가 없으면 none, 카드면 표본이면 face, 그 외 번호는 id-rule."""
    if collection_no is None:
        return CollectionNoBasis.NONE
    if card_id in FACE_COLLECTION_CARD_IDS:
        return CollectionNoBasis.FACE
    return CollectionNoBasis.ID_RULE


def hostname_matches(hostname: str, domain: str) -> bool:
    host = hostname.lower().rstrip(".")
    return host == domain or host.endswith("." + domain)


def is_japanese_image_host(hostname: str) -> bool:
    return any(hostname_matches(hostname, domain) for domain in JAPANESE_IMAGE_HOSTS)


def validate_http_url(value: str) -> str:
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("http 또는 https URL이어야 합니다.")
    return value


def reject_japanese_image_url(value: str) -> str:
    """일본판 카드 이미지 주소는 저장하지 않는다."""
    parsed = urlparse(value)
    if (
        parsed.scheme in {"http", "https"}
        and parsed.hostname
        and is_japanese_image_host(parsed.hostname)
    ):
        raise ValueError(
            "일본판 카드 이미지는 쓸 수 없습니다. "
            "한국판 이미지가 없으면 URL을 비우고 '준비 중'으로 표시합니다."
        )
    return value


def validate_korean_card_name(value: str) -> str:
    if not value or value != value.strip():
        raise ValueError("한국어 카드명의 빈 값과 앞뒤 공백은 허용하지 않습니다.")
    if _KANA_RE.search(value):
        raise ValueError("화면용 카드명에 일본어(가나)를 넣을 수 없습니다.")
    if not _HANGUL_RE.search(value):
        raise ValueError("화면용 카드명에는 한글이 있어야 합니다.")
    return value


def validate_deck_code_text(value: str) -> str:
    if not value or value != value.strip() or any(character.isspace() for character in value):
        raise ValueError("덱 코드는 공백 없이 적고, 대소문자를 바꾸지 않습니다.")
    if len(value) > 80:
        raise ValueError("덱 코드가 너무 깁니다.")
    return value


class Deck(BaseModel):
    model_config = ConfigDict(extra="forbid")

    deck_no: DeckNo
    series: Annotated[
        str,
        Field(strict=True, min_length=1, max_length=8, pattern=r"^[A-Z0-9]+$"),
    ]
    featured_pokemon: list[str] = Field(
        default_factory=list,
        description="대표 포켓몬 한국어 이름. 일본어 이름은 넣지 않는다.",
    )
    total_cards: Annotated[int, Field(strict=True, ge=60, le=60)] = 60
    kr_deck_code: str | None = Field(
        default=None,
        description="재조회까지 끝난 한국 공식 덱 코드. 검증 전에는 null.",
    )
    jp_source: str | None = Field(
        default=None,
        description="일본 공식 덱 페이지 링크. 카드 이미지로 쓰지 않는다.",
    )
    verification_status: VerificationStatus = VerificationStatus.PENDING

    @field_validator("featured_pokemon")
    @classmethod
    def featured_names_are_korean(cls, names: list[str]) -> list[str]:
        cleaned = [validate_korean_card_name(name) for name in names]
        if len(cleaned) != len(set(cleaned)):
            raise ValueError("대표 포켓몬 이름이 중복되었습니다.")
        return cleaned

    @field_validator("kr_deck_code")
    @classmethod
    def deck_code_shape(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return validate_deck_code_text(value)

    @field_validator("jp_source")
    @classmethod
    def official_deck_page(cls, value: str | None) -> str | None:
        if value is None:
            return None
        validate_http_url(value)
        parsed = urlparse(value)
        hostname = parsed.hostname or ""
        if not hostname_matches(hostname, "pokemon-card.com"):
            raise ValueError("jp_source는 일본 공식 덱 페이지(pokemon-card.com)만 허용합니다.")
        if parsed.path.lower().endswith(_IMAGE_SUFFIXES):
            raise ValueError("jp_source는 덱 정보 페이지여야 하며 카드 이미지 주소가 아닙니다.")
        return value

    @model_validator(mode="after")
    def check_status(self) -> Self:
        if self.verification_status is VerificationStatus.VERIFIED:
            if not self.featured_pokemon:
                raise ValueError("검증된 덱에는 한국어 대표 포켓몬이 하나 이상 있어야 합니다.")
            if self.deck_no != "101" and self.jp_source is None:
                raise ValueError(
                    "No.001~100을 검증하려면 일본 공식 덱 페이지 jp_source가 필요합니다."
                )
        if (
            self.verification_status is VerificationStatus.SOURCE_MISSING
            and self.jp_source is not None
        ):
            raise ValueError("출처를 찾지 못한 덱에는 jp_source를 넣지 않습니다.")
        if (
            self.kr_deck_code is not None
            and self.verification_status is not VerificationStatus.VERIFIED
        ):
            raise ValueError("검증되지 않은 덱에는 kr_deck_code를 넣지 않습니다.")
        return self


class Card(BaseModel):
    model_config = ConfigDict(extra="forbid")

    card_id: CardId
    collection_no: str | None = Field(
        default=None,
        description="컬렉션 번호. 예: 562/742. 기본 에너지는 null.",
    )
    collection_no_basis: CollectionNoBasis = Field(
        description=(
            "번호의 근거. face는 카드면에서 읽은 번호, "
            "id-rule은 카드 ID 숫자와 분모 742 규칙, none은 번호가 없는 카드."
        ),
    )
    name_ko: str | None = Field(default=None, description="화면에 쓰는 한국어 카드명.")
    name_ja: str | None = Field(
        default=None,
        description="내부 매핑 키. 화면에 표시하지 않는다.",
    )
    category: CardCategory | None = Field(
        default=None,
        description=(
            "한국 카드 DB에서 같은 카드로 확인한 분류. "
            "포켓몬, 트레이너스, 에너지. 기본 에너지는 energy. 미확인은 null."
        ),
    )
    image_url: str | None = Field(
        default=None,
        description="한국판 이미지 URL. 없거나 일본판이면 null이고 화면은 준비 중이다.",
    )
    image_source: str | None = Field(
        default=None, description="이미지 출처. 파일은 저장하지 않는다."
    )
    image_permission: ImagePermission = ImagePermission.PENDING

    @field_validator("collection_no")
    @classmethod
    def collection_shape(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if re.fullmatch(COLLECTION_NO_PATTERN, value) is None:
            raise ValueError("컬렉션 번호는 562/742 형식이어야 합니다.")
        return value

    @field_validator("name_ko")
    @classmethod
    def korean_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return validate_korean_card_name(value)

    @field_validator("name_ja")
    @classmethod
    def mapping_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not value or value != value.strip():
            raise ValueError("name_ja의 빈 값과 앞뒤 공백은 허용하지 않습니다.")
        return value

    @field_validator("image_url", "image_source")
    @classmethod
    def no_japanese_image(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return reject_japanese_image_url(value)

    @field_validator("image_url")
    @classmethod
    def image_url_shape(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return validate_http_url(value)

    @model_validator(mode="after")
    def check_image_permission(self) -> Self:
        allowed = {ImagePermission.OFFICIAL, ImagePermission.GRANTED}
        if self.image_url is not None:
            if self.image_permission not in allowed:
                raise ValueError(
                    "이미지 URL은 이용을 확인한 뒤에만 기록합니다. "
                    "미확인이면 URL을 비우고 화면에는 준비 중으로 둡니다."
                )
            if not self.image_source:
                raise ValueError("image_url에는 image_source가 필요합니다.")
        elif self.image_permission in allowed:
            raise ValueError(
                "이용이 허용된 이미지는 image_url이 있어야 합니다. 없으면 pending으로 둡니다."
            )
        return self

    @model_validator(mode="after")
    def check_collection_basis(self) -> Self:
        expected = collection_no_basis_for(self.card_id, self.collection_no)
        if self.collection_no_basis is not expected:
            raise ValueError(
                f"{self.card_id} 컬렉션 번호 근거는 {expected.value}입니다. "
                "id-rule은 카드면 확인이 아니므로 그 값만으로 검증 완료로 두지 않습니다."
            )
        return self


class DeckCardLine(BaseModel):
    model_config = ConfigDict(extra="forbid")

    card_id: CardId
    quantity: Annotated[int, Field(strict=True, ge=1, le=60)]


class DeckCards(BaseModel):
    """deck_cards.json 의 한 덱. 평탄한 행이 아니라 카드 배열을 가진다."""

    model_config = ConfigDict(extra="forbid")

    deck_no: DeckNo
    cards: list[DeckCardLine]


class DeckCode(BaseModel):
    model_config = ConfigDict(extra="forbid")

    deck_no: DeckNo
    kr_deck_code: str | None = None
    verification_status: VerificationStatus = VerificationStatus.PENDING
    verified_at: datetime | None = None

    @field_validator("kr_deck_code")
    @classmethod
    def deck_code_shape(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return validate_deck_code_text(value)

    @model_validator(mode="after")
    def check_code_status(self) -> Self:
        if self.verification_status is VerificationStatus.VERIFIED:
            if not self.kr_deck_code:
                raise ValueError("검증된 덱 코드가 비어 있습니다.")
            if self.verified_at is None:
                raise ValueError("검증된 덱 코드에는 verified_at이 필요합니다.")
        else:
            if self.verified_at is not None:
                raise ValueError("검증 전 덱 코드에는 verified_at을 넣지 않습니다.")
            if self.kr_deck_code is not None:
                raise ValueError("재조회 검증 전의 덱 코드는 데이터에 넣지 않습니다.")
        return self


class Dataset(BaseModel):
    model_config = ConfigDict(extra="forbid")

    decks: list[Deck]
    cards: list[Card]
    deck_cards: list[DeckCards]
    deck_codes: list[DeckCode]

    @model_validator(mode="after")
    def check_relations(self) -> Self:
        errors: list[str] = []
        decks_by_no: dict[str, Deck] = {}
        for deck in self.decks:
            if deck.deck_no in decks_by_no:
                errors.append(f"덱 번호 {deck.deck_no}가 중복입니다.")
            decks_by_no[deck.deck_no] = deck

        cards_by_id: dict[str, Card] = {}
        for card in self.cards:
            if card.card_id in cards_by_id:
                errors.append(f"card_id {card.card_id}가 중복입니다.")
            cards_by_id[card.card_id] = card

        codes_by_no: dict[str, DeckCode] = {}
        for row in self.deck_codes:
            if row.deck_no in codes_by_no:
                errors.append(f"deck_codes의 덱 번호 {row.deck_no}가 중복입니다.")
            codes_by_no[row.deck_no] = row
            if row.deck_no not in decks_by_no:
                errors.append(f"deck_codes의 {row.deck_no}가 decks.json에 없습니다.")

        seen_groups: set[str] = set()
        for group in self.deck_cards:
            if group.deck_no in seen_groups:
                errors.append(f"deck_cards의 덱 번호 {group.deck_no}가 중복입니다.")
            seen_groups.add(group.deck_no)
            deck = decks_by_no.get(group.deck_no)
            if deck is None:
                errors.append(f"deck_cards의 {group.deck_no}가 decks.json에 없습니다.")
                continue
            seen_ids: set[str] = set()
            total = 0
            for line in group.cards:
                if line.card_id in seen_ids:
                    errors.append(f"덱 {group.deck_no}에 card_id {line.card_id}가 중복입니다.")
                seen_ids.add(line.card_id)
                if line.card_id not in cards_by_id:
                    errors.append(f"덱 {group.deck_no}의 {line.card_id}가 cards.json에 없습니다.")
                total += line.quantity
            if total > 60:
                errors.append(
                    f"덱 {group.deck_no}의 카드 합이 {total}장입니다. 60장을 넘을 수 없습니다."
                )
            if deck.verification_status is VerificationStatus.VERIFIED and total != 60:
                errors.append(
                    f"검증된 덱 {group.deck_no}의 카드 합이 {total}장입니다. 60장이어야 합니다."
                )

        for deck in self.decks:
            if (
                deck.verification_status is VerificationStatus.VERIFIED
                and deck.deck_no not in seen_groups
            ):
                errors.append(
                    f"검증된 덱 {deck.deck_no}에 카드 목록이 없습니다. 60장이어야 합니다."
                )

        for deck in self.decks:
            code_row = codes_by_no.get(deck.deck_no)
            if deck.kr_deck_code is None:
                if code_row is not None and code_row.kr_deck_code is not None:
                    errors.append(
                        f"덱 {deck.deck_no}의 코드가 deck_codes에만 있습니다. "
                        "decks.kr_deck_code와 대소문자까지 같아야 합니다."
                    )
                continue
            same_code = (
                code_row is not None
                and code_row.verification_status is VerificationStatus.VERIFIED
                and code_row.kr_deck_code == deck.kr_deck_code
            )
            if not same_code:
                errors.append(
                    f"덱 {deck.deck_no}의 kr_deck_code는 deck_codes에서 재조회 검증된 값과 "
                    "대소문자까지 같아야 합니다."
                )

        if errors:
            raise ValueError("\n".join(errors))
        return self
