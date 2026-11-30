import { describe, expect, it } from "vitest";
import { diffDecks } from "./compare";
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
    jp_source: null,
    verification_status: "pending",
    verification_label: "검증 전",
    category_counts: { 포켓몬: 0, 트레이너스: 0, 에너지: 0, 미분류: 60 },
    cards: [],
    summary_ko: null,
    image_url: null,
    image_status: "준비 중",
    ...partial,
  };
}

describe("diffDecks", () => {
  const shared = card({ card_id: "MC-562", name_ko: "해피너스 ex", quantity: 1 });

  it("shows an empty difference when the two decks have the same cards", () => {
    const cards = [shared, card({ card_id: "MC-PSY", quantity: 19 })];
    expect(diffDecks(deck({ deck_no: "019", cards }), deck({ deck_no: "049", cards }))).toEqual([]);
  });

  it("lists Korean names and quantities when the decks differ", () => {
    const left = deck({
      deck_no: "019",
      cards: [shared, card({ card_id: "MC-631", name_ko: "ハピナスex", quantity: 2 })],
    });
    const right = deck({
      deck_no: "001",
      cards: [card({ card_id: "MC-562", name_ko: "해피너스 ex", quantity: 4 })],
    });
    const rows = diffDecks(left, right);
    expect(rows).toEqual([
      { card_id: "MC-562", name: "해피너스 ex", left: 1, right: 4 },
      { card_id: "MC-631", name: "준비 중", left: 2, right: 0 },
    ]);
    expect(JSON.stringify(rows)).not.toMatch(/[\u3040-\u30ff\u4e00-\u9fff]/);
  });
});
