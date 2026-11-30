from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

from ptcg101.dataset import load_dataset
from ptcg101.models import FACE_COLLECTION_CARD_IDS, Dataset
from ptcg101.public import to_public_dataset
from ptcg101.schema_export import schema_documents
from tests.conftest import ROOT, card, dataset_payload, deck

MOCKUP_DECK_CODE = "-".join(("i5gN", "4zgN", "7UdU", "lpVO"))
JP_IMAGE = "https://www.pokemon-card.com/assets/images/card/example.png"


def test_committed_dataset_loads() -> None:
    dataset = load_dataset(ROOT / "data")
    assert len(dataset.decks) == 100
    assert dataset.deck_codes == []
    assert all(deck.verification_status.value == "pending" for deck in dataset.decks)
    assert all(deck.kr_deck_code is None for deck in dataset.decks)
    named = [card for card in dataset.cards if card.name_ko is not None]
    deck_019 = next(deck for deck in dataset.decks if deck.deck_no == "019")
    assert len(named) == 761
    assert all(deck.featured_pokemon for deck in dataset.decks)
    assert deck_019.featured_pokemon == ["우렁찬꼬리 ex", "해피너스 ex"]
    assert all(card.image_url is None for card in dataset.cards)
    assert all(card.image_permission.value == "pending" for card in dataset.cards)
    assert all(
        card.image_source
        and card.image_source.startswith("https://pokemoncard.co.kr/cards/detail/")
        for card in named
    )
    by_id = {card.card_id: card for card in dataset.cards}
    weak_names = (
        "MC-632-Alumi",
        "MC-640",
        "MC-650",
        "MC-652",
        "MC-657",
        "MC-659",
        "MC-661",
        "MC-664",
        "MC-665",
        "MC-665-Alumi",
        "MC-669",
        "MC-669-Alumi",
        "MC-670",
        "MC-671",
        "MC-677-Alumi",
        "MC-682",
        "MC-686-Alumi",
        "MC-693-Alumi",
        "MC-698",
        "MC-698-Alumi",
        "MC-710",
        "MC-718",
        "MC-727",
        "MC-734",
    )
    for card_id in weak_names:
        assert by_id[card_id].name_ko is None
        assert by_id[card_id].image_source is None
        assert by_id[card_id].category is None
    assert by_id["MC-GRA-Alumi"].name_ko == "기본 풀 에너지"
    assert by_id["MC-FIR-Alumi"].name_ko == "기본 불꽃 에너지"
    assert by_id["MC-WAT-Alumi"].name_ko == "기본 물 에너지"
    assert by_id["MC-LIG-Alumi"].name_ko == "기본 번개 에너지"
    assert by_id["MC-FIG-Alumi"].name_ko == "기본 격투 에너지"
    assert by_id["MC-PSY-Alumi"].name_ko is None
    assert by_id["MC-DAR-Alumi"].name_ko is None
    assert by_id["MC-MET-Alumi"].name_ko is None
    energy = [card for card in dataset.cards if card.category and card.category.value == "energy"]
    assert len(energy) == 16
    assert all(card.collection_no is None for card in energy)
    pokemon = [
        card for card in dataset.cards if card.category and card.category.value == "포켓몬"
    ]
    trainers = [
        card for card in dataset.cards if card.category and card.category.value == "트레이너스"
    ]
    assert len(pokemon) == 743
    assert len(trainers) == 5
    assert all(card.name_ko for card in pokemon + trainers)
    unclassified = [card for card in dataset.cards if card.category is None]
    assert len(unclassified) == 128
    assert all(card.name_ko is None for card in unclassified)
    assert by_id["MC-562"].category is not None and by_id["MC-562"].category.value == "포켓몬"
    assert by_id["MC-639"].category is None and by_id["MC-639"].name_ko is None
    assert by_id["MC-651"].category is None
    assert all(by_id[f"MC-{number}"].category is None for number in range(736, 743))
    stored = json.dumps(
        {"decks": [deck.model_dump() for deck in dataset.decks]},
        ensure_ascii=False,
    )
    assert "pokemon_count" not in stored
    assert "22/19/19" not in stored


def test_collection_no_basis_separates_face_samples_from_id_rule() -> None:
    dataset = load_dataset(ROOT / "data")
    cards = dataset.cards
    assert len(cards) == 892
    by_id = {card.card_id: card for card in cards}
    assert set(FACE_COLLECTION_CARD_IDS) <= set(by_id)
    face = [card for card in cards if card.collection_no_basis.value == "face"]
    assert {card.card_id for card in face} == set(FACE_COLLECTION_CARD_IDS)
    assert all(
        card.collection_no is not None and card.collection_no.endswith("/742") for card in face
    )
    numbered = [card for card in cards if card.collection_no is not None]
    assert all(
        card.collection_no_basis.value == "id-rule"
        for card in numbered
        if card.card_id not in FACE_COLLECTION_CARD_IDS
    )
    assert all(
        card.collection_no is None and card.collection_no_basis.value == "none"
        for card in cards
        if card.collection_no is None
    )
    assert all(deck.verification_status.value == "pending" for deck in dataset.decks)
    public = json.dumps(to_public_dataset(dataset), ensure_ascii=False)
    assert "collection_no_basis" not in public
    assert "id-rule" not in public


def test_collection_basis_rejects_face_label_on_an_unsampled_card() -> None:
    with pytest.raises(ValidationError, match="id-rule"):
        Dataset.model_validate(dataset_payload(cards=[card(collection_no_basis="face")]))


def test_collection_basis_rejects_id_rule_for_a_face_sample() -> None:
    with pytest.raises(ValidationError, match="face"):
        Dataset.model_validate(
            dataset_payload(
                cards=[
                    card(
                        card_id="MC-562",
                        collection_no="562/742",
                        collection_no_basis="id-rule",
                    )
                ]
            )
        )


def test_schema_files_match_models() -> None:
    for filename, document in schema_documents().items():
        saved = json.loads((ROOT / "data" / "schema" / filename).read_text(encoding="utf-8"))
        assert saved == document


def test_cards_schema_marks_name_ja_as_internal() -> None:
    text = json.dumps(schema_documents()["cards.schema.json"], ensure_ascii=False)
    assert "화면에 표시하지 않는다" in text
    assert "pending" in text


def test_pending_partial_deck_is_valid() -> None:
    dataset = Dataset.model_validate(dataset_payload())
    assert dataset.decks[0].verification_status.value == "pending"
    assert dataset.decks[0].kr_deck_code is None


def test_deck_no_must_be_three_digit_string() -> None:
    with pytest.raises(ValidationError):
        Dataset.model_validate(dataset_payload(decks=[deck(deck_no="19")]))
    with pytest.raises(ValidationError):
        Dataset.model_validate(dataset_payload(decks=[deck(deck_no=19)]))


def test_featured_pokemon_rejects_japanese_name() -> None:
    with pytest.raises(ValidationError, match="일본어"):
        Dataset.model_validate(dataset_payload(decks=[deck(featured_pokemon=["ハピナスex"])]))


def test_name_ko_rejects_japanese_name() -> None:
    with pytest.raises(ValidationError, match="일본어"):
        Dataset.model_validate(dataset_payload(cards=[card(name_ko="ハピナスex")]))


def test_unverified_status_string_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Dataset.model_validate(dataset_payload(decks=[deck(verification_status="unverified")]))


def test_japanese_image_url_is_rejected() -> None:
    with pytest.raises(ValidationError, match="일본판"):
        Dataset.model_validate(
            dataset_payload(
                cards=[
                    card(
                        image_url=JP_IMAGE,
                        image_source="일본 공식",
                        image_permission="official",
                    )
                ]
            )
        )


def test_pending_permission_cannot_store_image_url() -> None:
    with pytest.raises(ValidationError, match="준비 중"):
        Dataset.model_validate(
            dataset_payload(
                cards=[
                    card(
                        image_url="https://pokemoncard.co.kr/cards/example.png",
                        image_source="한국 공식 카드 DB",
                        image_permission="pending",
                    )
                ]
            )
        )


def test_allowed_korean_image_url() -> None:
    dataset = Dataset.model_validate(
        dataset_payload(
            cards=[
                card(
                    image_url="https://pokemoncard.co.kr/cards/example.png",
                    image_source="한국 공식 카드 DB 예시. 실제 카드가 아님.",
                    image_permission="official",
                )
            ]
        )
    )
    assert dataset.cards[0].image_url is not None


def test_pending_deck_cannot_store_deck_code() -> None:
    with pytest.raises(ValidationError):
        Dataset.model_validate(dataset_payload(decks=[deck(kr_deck_code="TEST-not-real")]))


def test_verified_code_must_match_exactly() -> None:
    verified_deck = deck(
        deck_no="001",
        featured_pokemon=["테스트몬 ex"],
        jp_source="https://www.pokemon-card.com/ex/mc/list/001",
        verification_status="verified",
        kr_deck_code="TEST-not-real",
    )
    payload = dataset_payload(
        decks=[verified_deck],
        deck_cards=[{"deck_no": "001", "cards": [{"card_id": "MC-900", "quantity": 60}]}],
        deck_codes=[
            {
                "deck_no": "001",
                "kr_deck_code": "test-not-real",
                "verification_status": "verified",
                "verified_at": "2026-11-30T00:00:00Z",
            }
        ],
    )
    with pytest.raises(ValidationError, match="대소문자"):
        Dataset.model_validate(payload)
    payload["deck_codes"][0]["kr_deck_code"] = "TEST-not-real"
    dataset = Dataset.model_validate(payload)
    assert dataset.decks[0].kr_deck_code == "TEST-not-real"


def test_verified_deck_without_card_list_is_rejected() -> None:
    payload = dataset_payload(
        decks=[
            deck(
                featured_pokemon=["테스트몬 ex"],
                jp_source="https://www.pokemon-card.com/ex/mc/list/019",
                verification_status="verified",
            )
        ],
        deck_cards=[],
    )
    with pytest.raises(ValidationError, match="60장"):
        Dataset.model_validate(payload)


def test_verified_deck_requires_sixty_cards() -> None:
    payload = dataset_payload(
        decks=[
            deck(
                featured_pokemon=["테스트몬 ex"],
                jp_source="https://www.pokemon-card.com/ex/mc/list/019",
                verification_status="verified",
            )
        ]
    )
    with pytest.raises(ValidationError, match="60장"):
        Dataset.model_validate(payload)


def test_unknown_card_reference_is_rejected() -> None:
    payload = dataset_payload(
        deck_cards=[{"deck_no": "019", "cards": [{"card_id": "MC-901", "quantity": 1}]}]
    )
    with pytest.raises(ValidationError, match="cards.json"):
        Dataset.model_validate(payload)


def test_extra_field_is_rejected() -> None:
    raw = card()
    raw["name_en"] = "Testmon ex"
    with pytest.raises(ValidationError):
        Dataset.model_validate(dataset_payload(cards=[raw]))


def test_source_missing_hidden_deck() -> None:
    dataset = Dataset.model_validate(
        dataset_payload(
            decks=[deck(deck_no="101", verification_status="source_missing")],
            deck_cards=[],
        )
    )
    assert dataset.decks[0].jp_source is None


def test_jp_source_cannot_be_an_image() -> None:
    with pytest.raises(ValidationError, match="이미지"):
        Dataset.model_validate(
            dataset_payload(
                decks=[deck(jp_source="https://www.pokemon-card.com/cards/example.png")]
            )
        )


def test_mockup_deck_code_is_not_in_committed_data() -> None:
    offenders: list[str] = []
    for relative in (
        "data/decks.json",
        "data/cards.json",
        "data/deck_cards.json",
        "data/deck_codes.json",
        "data/jp/deck_meta.json",
    ):
        if MOCKUP_DECK_CODE in (ROOT / relative).read_text(encoding="utf-8"):
            offenders.append(relative)
    assert offenders == []


def test_readme_links_principles_first() -> None:
    first = ROOT.joinpath("README.md").read_text(encoding="utf-8").splitlines()[0]
    assert first == "[기본 원칙](docs/principles.md)"


def test_principles_doc_forbids_japanese_images() -> None:
    text = (ROOT / "docs" / "principles.md").read_text(encoding="utf-8")
    assert "일본판 이미지를 쓰지 않고 '준비 중'으로 표시한다." in text
    assert "검증 전 값" in text


def test_v1_script_names_exist() -> None:
    for name in (
        "collect_jp_decks.py",
        "collect_kr_cards.py",
        "match_cards.py",
        "generate_deck_codes.py",
        "validate_dataset.py",
    ):
        assert (ROOT / "scripts" / name).is_file()


def test_validate_cli_accepts_committed_data() -> None:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "validate_dataset.py")],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_validate_cli_rejects_bad_data(tmp_path) -> None:
    for name in ("decks.json", "cards.json", "deck_cards.json", "deck_codes.json"):
        (tmp_path / name).write_text("{}", encoding="utf-8")
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "validate_dataset.py"),
            "--data-dir",
            str(tmp_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1


def test_deck_code_generator_is_not_implemented() -> None:
    for name in (
        "generate_deck_codes.py",
    ):
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / name)],
            check=False,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 2


def test_no_card_image_files_are_committed() -> None:
    # 공유용 글자 이미지 한 장만 허용한다. 카드 사진이 아니다.
    text_og = Path("web/public/og/text.png")
    text_og_sha256 = "84785390425bdbbd9e94b43a735223bd4d6d50b1eb0693d4f607020770248ede"
    suffixes = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif"}
    skipped = {".git", ".venv", "node_modules", "dist"}
    images = [
        path.relative_to(ROOT)
        for path in ROOT.rglob("*")
        if path.is_file()
        and path.suffix.lower() in suffixes
        and not any(part in skipped for part in path.parts)
    ]
    assert images == [text_og]
    digest = hashlib.sha256((ROOT / text_og).read_bytes()).hexdigest()
    assert digest == text_og_sha256
