import { describe, expect, it } from "vitest";
import { filterDecks, koreanImage, listImage, matchesKind, matchesQuery } from "./search";
import type { PublicDeck } from "./types";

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

const decks = [
  deck({ deck_no: "001" }),
  deck({ deck_no: "010" }),
  deck({ deck_no: "100" }),
  deck({
    deck_no: "019",
    featured_pokemon: ["해피너스 ex"],
    cards: [
      {
        card_id: "MC-562",
        collection_no: "562/742",
        name_ko: "해피너스 ex",
        name_status: null,
        category: "포켓몬",
        quantity: 1,
        image_url: null,
        image_status: "준비 중",
        image_source: null,
        image_permission: "pending",
      },
    ],
  }),
  deck({
    deck_no: "020",
    featured_pokemon: ["메가루카리오 ex"],
  }),
  deck({
    deck_no: "101",
    verification_status: "source_missing",
    verification_label: "미확인",
    summary_ko: "구성은 확인되지 않았습니다.",
  }),
];

describe("matchesQuery", () => {
  it("finds a deck by the printed number", () => {
    expect(filterDecks(decks, "1", "all").map((item) => item.deck_no)).toEqual(["001"]);
    expect(filterDecks(decks, "01", "all").map((item) => item.deck_no)).toEqual(["001"]);
    expect(filterDecks(decks, "001", "all").map((item) => item.deck_no)).toEqual(["001"]);
    expect(filterDecks(decks, "19", "all").map((item) => item.deck_no)).toEqual(["019"]);
    expect(filterDecks(decks, "019", "all").map((item) => item.deck_no)).toEqual(["019"]);
    expect(filterDecks(decks, "100", "all").map((item) => item.deck_no)).toEqual(["100"]);
    expect(filterDecks(decks, "101", "all").map((item) => item.deck_no)).toEqual(["101"]);
    expect(filterDecks(decks, "000", "all")).toEqual([]);
    expect(filterDecks(decks, "102", "all")).toEqual([]);
  });

  it("finds a deck by a Korean name and ignores an unmapped name", () => {
    expect(matchesQuery(decks[0], "해피너스")).toBe(false);
    expect(filterDecks(decks, "해피너스", "all").map((item) => item.deck_no)).toEqual(["019"]);
  });
});

describe("matchesKind", () => {
  it("separates pokemon ex from mega evolution ex by Korean names", () => {
    expect(filterDecks(decks, "", "ex").map((item) => item.deck_no)).toEqual(["019"]);
    expect(filterDecks(decks, "", "mega").map((item) => item.deck_no)).toEqual(["020"]);
    expect(matchesKind(decks[0], "ex")).toBe(false);
  });
});

describe("type and key card filters", () => {
  const rows = [
    deck({
      deck_no: "019",
      featured_pokemon: ["해피너스 ex"],
      types_ko: ["초", "무색"],
      key_cards_ko: ["해피너스 ex"],
    }),
    deck({ deck_no: "001", types_ko: ["불"], key_cards_ko: ["리자몽 ex"] }),
  ];

  it("keeps a deck only when the Korean type and key card both match", () => {
    expect(filterDecks(rows, "", "all", "초").map((item) => item.deck_no)).toEqual(["019"]);
    expect(filterDecks(rows, "", "all", "드래곤")).toEqual([]);
    expect(filterDecks(rows, "", "all", "", "해피너스 ex").map((item) => item.deck_no)).toEqual([
      "019",
    ]);
    expect(filterDecks(rows, "19", "ex", "초", "해피너스 ex").map((item) => item.deck_no)).toEqual([
      "019",
    ]);
    expect(filterDecks(rows, "1", "all", "초", "해피너스 ex")).toEqual([]);
  });
});

describe("listImage", () => {
  it("uses only the deck image and drops a Japanese host", () => {
    const sample = deck({
      deck_no: "019",
      image_url: "https://www.pokemon-card.com/assets/images/card.png",
      cards: [
        {
          card_id: "MC-562",
          collection_no: "562/742",
          name_ko: "해피너스 ex",
          name_status: null,
          category: "포켓몬",
          quantity: 1,
          image_url: "https://pokemoncard.co.kr/cards/MC_562.webp",
          image_status: "표시",
          image_source: null,
          image_permission: "granted",
        },
      ],
    });
    expect(listImage(sample)).toBeNull();
  });
});

describe("koreanImage", () => {
  it("drops Japanese card image hosts", () => {
    expect(koreanImage(null)).toBeNull();
    expect(koreanImage("https://www.pokemon-card.com/assets/images/card.png")).toBeNull();
    expect(koreanImage("https://pokecahack.com/wp-content/uploads/mc.png")).toBeNull();
    expect(koreanImage("https://pokemoncard.co.kr/example/card.png")).toBe(
      "https://pokemoncard.co.kr/example/card.png",
    );
  });
});
