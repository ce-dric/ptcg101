import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { findCardsByKoreanName } from "./cardSearch";
import { decks } from "./decks";
import { CardSearch } from "./pages/CardSearchPage";
import type { PublicCard, PublicDeck } from "./types";

function card(partial: Partial<PublicCard> & Pick<PublicCard, "card_id" | "name_ko">): PublicCard {
  return {
    collection_no: null,
    name_status: partial.name_ko ? null : "준비 중",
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

describe("카드 이름으로 덱 찾기", () => {
  it("이름이 있는 카드만 덱을 거르고 번호 검색은 하지 않는다", () => {
    const rows = [
      deck({
        deck_no: "019",
        cards: [card({ card_id: "MC-562", name_ko: "해피너스 ex", quantity: 2 }), card({ card_id: "MC-651", name_ko: null })],
      }),
      deck({
        deck_no: "001",
        cards: [card({ card_id: "MC-083", name_ko: "메가리자몽Y ex" })],
      }),
    ];
    expect(findCardsByKoreanName(rows, "해피너스").map((hit) => hit.decks.map((deck) => deck.deck_no))).toEqual([["019"]]);
    expect(findCardsByKoreanName(rows, "019")).toEqual([]);
    expect(findCardsByKoreanName(rows, "리사이클")).toEqual([]);
    const markup = renderToStaticMarkup(
      <MemoryRouter initialEntries={["/cards?q=해피너스"]}>
        <CardSearch decks={rows} />
      </MemoryRouter>,
    );
    expect(markup).toContain("해피너스 ex");
    expect(markup).toContain('href="/deck/019"');
    expect(markup).not.toContain("<img ");
    expect(markup).not.toContain("name_ja");
    expect(markup).not.toMatch(/[\u3040-\u30ff]/);
  });

  it("기록된 해피너스 ex는 019를 포함한다", () => {
    const hits = findCardsByKoreanName(decks, "해피너스 ex");
    expect(hits.some((hit) => hit.name === "해피너스 ex" && hit.decks.some((deck) => deck.deck_no === "019"))).toBe(true);
    expect(JSON.stringify(hits)).not.toMatch(/[\u3040-\u30ff]/);
  });
});
