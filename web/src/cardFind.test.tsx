import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { decksWithCard } from "./cardFind";
import generated from "./generated/decks.json";
import CardFindPage from "./pages/CardFindPage";
import DeckListPage from "./pages/DeckListPage";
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

function deck(partial: Partial<PublicDeck> & Pick<PublicDeck, "deck_no" | "cards">): PublicDeck {
  return {
    series: "MC",
    featured_pokemon: [],
    total_cards: 60,
    kr_deck_code: null,
    jp_source: null,
    verification_status: "pending",
    verification_label: "검증 전",
    category_counts: { 포켓몬: 0, 트레이너스: 0, 에너지: 0, 미분류: 60 },
    summary_ko: null,
    image_url: null,
    image_status: "준비 중",
    ...partial,
  };
}

describe("카드로 덱 찾기", () => {
  it("한국어 카드명이 있는 덱만 고르고 번호 검색과 섞지 않는다", () => {
    const decks = [
      deck({
        deck_no: "019",
        cards: [card({ card_id: "MC-562", name_ko: "해피너스 ex" }), card({ card_id: "MC-9", name_ko: "ピカチュウ" })],
      }),
      deck({ deck_no: "001", cards: [card({ card_id: "MC-1", name_ko: "리자몽 ex" })] }),
    ];
    expect(decksWithCard(decks, "해피너스").map((hit) => hit.deck.deck_no)).toEqual(["019"]);
    expect(decksWithCard(decks, "019")).toEqual([]);
    expect(decksWithCard(decks, "ピカチュウ")).toEqual([]);
    expect(decksWithCard(decks, "해피너스")[0]?.names).toEqual(["해피너스 ex"]);

    const stored = (generated as { decks: PublicDeck[] }).decks;
    const happy = decksWithCard(stored, "해피너스 ex").map((hit) => hit.deck.deck_no);
    expect(happy).toContain("019");
    expect(happy).not.toContain("001");
  });

  it("결과 화면에는 한국어 이름만 있고 번호 검색 칸과 다르다", () => {
    const page = renderToStaticMarkup(
      <MemoryRouter initialEntries={["/cards?name=해피너스"]}>
        <CardFindPage />
      </MemoryRouter>,
    );
    expect(page).toContain('id="card-name"');
    expect(page).not.toContain('id="deck-query"');
    expect(page).toContain('href="/deck/019"');
    expect(page).toContain("해피너스 ex");
    expect(page).not.toContain('href="/deck/001"');
    expect(page).not.toMatch(/[\u3040-\u30ff]/);
    expect(page).not.toContain("name_ja");
    expect(page).not.toContain("<img");

    const numberSearch = renderToStaticMarkup(
      <MemoryRouter initialEntries={["/cards?name=019"]}>
        <CardFindPage />
      </MemoryRouter>,
    );
    expect(numberSearch).toContain("이 이름의 카드가 들어 있는 덱이 없습니다.");
    expect(numberSearch).not.toContain('href="/deck/019"');

    const list = renderToStaticMarkup(
      <MemoryRouter>
        <DeckListPage />
      </MemoryRouter>,
    );
    expect(list).toContain('href="/cards"');
    expect(list).toContain('id="deck-query"');
  });
});
