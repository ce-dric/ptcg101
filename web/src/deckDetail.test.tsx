import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import {
  cardSource,
  cardTitle,
  displayCardImage,
  featuredLabel,
  koreanCardPage,
  visibleDeckCode,
} from "./deckDetail";
import generated from "./generated/decks.json";
import { DeckDetail } from "./pages/DeckPage";
import type { PublicCard, PublicDeck } from "./types";

function card(partial: Partial<PublicCard> & Pick<PublicCard, "card_id">): PublicCard {
  return {
    collection_no: null,
    name_ko: null,
    name_status: "준비 중",
    category: "미분류",
    quantity: 1,
    image_url: null,
    image_status: "준비 중",
    image_source: null,
    image_permission: "pending",
    ...partial,
  };
}

function deck(partial: Partial<PublicDeck> & Pick<PublicDeck, "deck_no">): PublicDeck {
  return {
    series: "MC",
    featured_pokemon: [],
    total_cards: 60,
    kr_deck_code: null,
    jp_source: "https://www.pokemon-card.com/ex/mc/list/019",
    verification_status: "pending",
    verification_label: "검증 전",
    category_counts: { 포켓몬: 4, 트레이너스: 5, 에너지: 6, 미분류: 45 },
    cards: [],
    summary_ko: null,
    image_url: null,
    image_status: "준비 중",
    ...partial,
  };
}

function html(item: PublicDeck): string {
  return renderToStaticMarkup(
    <MemoryRouter>
      <DeckDetail deck={item} />
    </MemoryRouter>,
  );
}

describe("덱 상세", () => {
  it("검증된 코드만 복사할 수 있다", () => {
    expect(visibleDeckCode(deck({ deck_no: "019", kr_deck_code: "ABCD-EFGH-IJKL-MNOP" }))).toBeNull();
    expect(
      visibleDeckCode(
        deck({
          deck_no: "019",
          verification_status: "verified",
          kr_deck_code: "ABCD-EFGH-IJKL-MNOP",
        }),
      ),
    ).toBe("ABCD-EFGH-IJKL-MNOP");
    expect(visibleDeckCode(deck({ deck_no: "019", verification_status: "verified" }))).toBeNull();

    const hidden = html(deck({ deck_no: "019", kr_deck_code: "ABCD-EFGH-IJKL-MNOP" }));
    expect(hidden).toContain("검증 전");
    expect(hidden).not.toContain("ABCD-EFGH-IJKL-MNOP");
    expect(hidden).not.toContain("덱 코드 복사");

    const shown = html(
      deck({
        deck_no: "019",
        verification_status: "verified",
        verification_label: "검증됨",
        kr_deck_code: "ABCD-EFGH-IJKL-MNOP",
      }),
    );
    expect(shown).toContain("ABCD-EFGH-IJKL-MNOP");
    expect(shown).toContain("덱 코드 복사");
  });

  it("60장 목록에 한국 이름, 장수, 컬렉션 번호를 보여주고 이미지는 허락된 것만 쓴다", () => {
    const pending = card({
      card_id: "MC-1",
      name_ko: null,
      quantity: 3,
      collection_no: "001/742",
      image_url: "https://pokemoncard.co.kr/cards/mc-1.png",
      image_permission: "pending",
    });
    const allowed = card({
      card_id: "MC-562",
      name_ko: "해피너스 ex",
      quantity: 2,
      collection_no: "562/742",
      category: "포켓몬",
      image_url: "https://pokemoncard.co.kr/cards/mc-562.png",
      image_permission: "granted",
      image_source: "https://pokemoncard.co.kr/cards/detail/mc-562",
    });
    const japanese = card({
      card_id: "MC-9",
      name_ko: "테스트몬",
      quantity: 1,
      image_url: "https://www.pokemon-card.com/assets/images/card_images/large/MC/x.png",
      image_permission: "official",
    });
    expect(displayCardImage(pending)).toBeNull();
    expect(displayCardImage(japanese)).toBeNull();
    expect(displayCardImage(allowed)?.alt).toBe("해피너스 ex");
    expect(cardTitle(pending)).toBe("준비 중 ×3");
    expect(koreanCardPage("https://www.pokemon-card.com/ex/mc/list/019")).toBeNull();

    const markup = html(
      deck({
        deck_no: "019",
        featured_pokemon: ["해피너스 ex", "우렁찬꼬리 ex"],
        cards: [pending, allowed, japanese],
      }),
    );
    expect(markup).toContain("DECK No.019");
    expect(markup).toContain("해피너스 ex, 우렁찬꼬리 ex");
    expect(markup).toContain("포켓몬");
    expect(markup).toContain("4장");
    expect(markup).toContain("트레이너스");
    expect(markup).toContain("5장");
    expect(markup).toContain("에너지");
    expect(markup).toContain("6장");
    expect(markup).toContain("미분류");
    expect(markup).toContain("45장");
    expect(markup).toContain("준비 중 ×3");
    expect(markup).toContain("001/742");
    expect(markup).toContain("해피너스 ex ×2");
    expect(markup).toContain("562/742");
    expect(markup).toContain("https://pokemoncard.co.kr/cards/mc-562.png");
    expect(markup).not.toContain("pokemon-card.com/assets");
    expect(markup).not.toContain("card_images");
    expect(markup).toContain("일본 공식 덱 정보");
    expect(markup).toContain("한국 공식 덱메이커");
    expect(featuredLabel(deck({ deck_no: "001" }))).toBe("준비 중");
  });

  it("내보낸 No.019는 기록된 한국 카드만 보여주고 덱 코드는 검증 전이다", () => {
    const item = (generated as { decks: PublicDeck[] }).decks.find((entry) => entry.deck_no === "019");
    if (!item) throw new Error("019가 없습니다.");
    const markup = html(item);
    expect(markup).toContain("DECK No.019");
    expect(markup).toContain("우렁찬꼬리 ex, 해피너스 ex");
    expect(markup).toContain("삐삐 ×2");
    expect(markup).toContain("285/742");
    expect(markup).toContain("해피너스 ex ×1");
    expect(markup).toContain("562/742");
    expect(markup).toContain("출처");
    expect(markup).toContain("https://pokemoncard.co.kr/cards/detail/BS2026001285");
    expect(markup).toContain("오류 제보");
    expect(markup).not.toContain("type=\"file\"");
    expect(markup).toContain(`포켓몬`);
    expect(markup).toContain(`${item.category_counts.포켓몬}장`);
    expect(markup).toContain(`${item.category_counts.에너지}장`);
    expect(markup).toContain(`${item.category_counts.미분류}장`);
    expect(markup).toContain("검증 전");
    expect(markup).not.toContain("덱 코드 복사");
    expect(markup).not.toContain("i5gN");
    expect(markup).not.toContain("<img");
    expect(markup).not.toMatch(/[\u3040-\u30ff]/);
  });

  it("카드 출처는 저장된 페이지만 연결하고 일본판 이미지는 주소도 남기지 않는다", () => {
    expect(cardSource(null)).toEqual({ kind: "text", text: "출처 준비 중" });
    expect(cardSource("https://pokemoncard.co.kr/cards/detail/BS2026001562")).toEqual({
      kind: "link",
      href: "https://pokemoncard.co.kr/cards/detail/BS2026001562",
      label: "한국 공식 카드 정보",
    });
    const japanesePage = cardSource("https://www.pokemon-card.com/ex/mc/list/019");
    expect(japanesePage).toEqual({
      kind: "link",
      href: "https://www.pokemon-card.com/ex/mc/list/019",
      label: "일본 공식 페이지",
    });
    const japaneseImage = "https://www.pokemon-card.com/assets/images/card_images/large/MC/x.png";
    expect(cardSource(japaneseImage)).toEqual({ kind: "text", text: "일본판 이미지는 쓰지 않습니다" });
    const markup = html(
      deck({
        deck_no: "019",
        cards: [
          card({
            card_id: "MC-1",
            image_source: japaneseImage,
            image_url: japaneseImage,
            image_permission: "official",
          }),
        ],
      }),
    );
    expect(markup).toContain("일본판 이미지는 쓰지 않습니다");
    expect(markup).not.toContain("card_images");
    expect(markup).not.toContain("<img");
  });
});
