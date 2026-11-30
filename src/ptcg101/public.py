"""화면에 넘기는 데이터.

이 모듈의 반환값만 사이트에 쓴다. name_ja 는 넣지 않는다.
한국판 이미지가 없으면 image_url 은 null 이고 image_status 는 '준비 중'이다.
카테고리 장수는 저장된 값이 아니라 카드 장수를 합쳐 계산한다.
"""

from __future__ import annotations

from ptcg101.models import Card, Dataset, DeckCards
from ptcg101.policy import PREPARING_LABEL, VERIFICATION_LABELS

CATEGORY_LABELS = {
    "포켓몬": "포켓몬",
    "트레이너스": "트레이너스",
    "에너지": "에너지",
    "energy": "에너지",
}
UNCLASSIFIED_LABEL = "미분류"

PUBLIC_CARD_KEYS = frozenset(
    {
        "card_id",
        "collection_no",
        "name_ko",
        "name_status",
        "category",
        "quantity",
        "image_url",
        "image_status",
        "image_source",
        "image_permission",
    }
)


def category_label(category: str | None) -> str:
    if category is None:
        return UNCLASSIFIED_LABEL
    return CATEGORY_LABELS[category]


def category_counts(group: DeckCards | None, cards_by_id: dict[str, Card]) -> dict[str, int]:
    counts = {"포켓몬": 0, "트레이너스": 0, "에너지": 0, UNCLASSIFIED_LABEL: 0}
    if group is None:
        return counts
    for line in group.cards:
        category = cards_by_id[line.card_id].category
        label = category_label(None if category is None else category.value)
        counts[label] += line.quantity
    return counts


def to_public_card(card: Card, quantity: int) -> dict[str, object]:
    show_image = card.image_url is not None
    payload: dict[str, object] = {
        "card_id": card.card_id,
        "collection_no": card.collection_no,
        "name_ko": card.name_ko,
        "name_status": None if card.name_ko else PREPARING_LABEL,
        "category": category_label(None if card.category is None else card.category.value),
        "quantity": quantity,
        "image_url": card.image_url if show_image else None,
        "image_status": None if show_image else PREPARING_LABEL,
        "image_source": card.image_source,
        "image_permission": card.image_permission.value,
    }
    if set(payload) != PUBLIC_CARD_KEYS:
        raise RuntimeError("화면용 카드 필드가 바뀌었습니다. name_ja를 넣지 않았는지 확인하세요.")
    return payload


def to_public_deck(dataset: Dataset, deck_no: str) -> dict[str, object]:
    decks = [deck for deck in dataset.decks if deck.deck_no == deck_no]
    if len(decks) != 1:
        raise KeyError(f"덱 {deck_no}가 없습니다.")
    deck = decks[0]
    groups = [group for group in dataset.deck_cards if group.deck_no == deck_no]
    group = groups[0] if groups else None
    cards_by_id = {card.card_id: card for card in dataset.cards}
    cards = (
        []
        if group is None
        else [to_public_card(cards_by_id[line.card_id], line.quantity) for line in group.cards]
    )
    status = deck.verification_status.value
    return {
        "deck_no": deck.deck_no,
        "series": deck.series,
        "featured_pokemon": list(deck.featured_pokemon),
        "total_cards": deck.total_cards,
        "kr_deck_code": deck.kr_deck_code,
        "jp_source": deck.jp_source,
        "verification_status": status,
        "verification_label": VERIFICATION_LABELS[status],
        "category_counts": category_counts(group, cards_by_id),
        "cards": cards,
    }


def to_public_dataset(dataset: Dataset) -> dict[str, object]:
    decks = [
        to_public_deck(dataset, deck.deck_no)
        for deck in sorted(dataset.decks, key=lambda item: item.deck_no)
    ]
    return {"decks": decks}
