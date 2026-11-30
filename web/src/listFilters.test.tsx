import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { decks } from "./decks";
import generatedFilters from "./generated/filters.json";
import { filterDeckList, listImageSrc, presentMainCards, presentTypes } from "./listFilters";
import { DeckListItem } from "./pages/DeckListPage";
import DeckListPage from "./pages/DeckListPage";
import type { PublicCard, PublicDeck } from "./types";

function card(id: string, image: string | null): PublicCard {
  return {
    card_id: id,
    collection_no: null,
    name_ko: null,
    name_status: "준비 중",
    category: "미분류",
    quantity: 1,
    image_url: image,
    image_status: image ? "표시" : "준비 중",
    image_source: null,
    image_permission: "pending",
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

describe("목록 필터", () => {
  it("저장된 타입과 한국판 주요 카드만 고르고 없는 타입은 만들지 않는다", () => {
    const types = presentTypes();
    expect(types.map((item) => item.label)).toEqual([
      "불",
      "물",
      "풀",
      "번개",
      "초",
      "격투",
      "악",
      "강철",
      "무색",
      "드래곤",
    ]);
    expect(types.some((item) => item.id === "fairy")).toBe(false);
    const cards = presentMainCards();
    expect(cards).toContainEqual({ id: "MC-562", label: "해피너스 ex" });
    expect(cards.some((item) => /[\u3040-\u30ff]/.test(item.label))).toBe(false);

    const psychic = filterDeckList(decks, "", "all", "psychic", null).map((item) => item.deck_no);
    expect(psychic).toContain("019");
    expect(psychic).not.toContain("001");
    const happy = filterDeckList(decks, "", "all", null, "MC-562").map((item) => item.deck_no);
    expect(happy).toEqual(["019", "049"]);
    expect(filterDeckList(decks, "", "all", "fairy", null).length).toBe(decks.length);
  });

  it("목록은 덱당 대표 이미지 한 장만 요청한다", () => {
    const item = deck({
      deck_no: "019",
      image_url: "https://pokemoncard.co.kr/cards/representative.png",
      image_status: "표시",
      cards: Array.from({ length: 60 }, (_, index) =>
        card(`MC-${index}`, `https://pokemoncard.co.kr/cards/${index}.png`),
      ),
    });
    const markup = renderToStaticMarkup(
      <MemoryRouter>
        <DeckListItem deck={item} />
      </MemoryRouter>,
    );
    expect(markup.match(/<img /g)).toHaveLength(1);
    expect(markup).toContain("https://pokemoncard.co.kr/cards/representative.png");
    expect(markup).not.toContain("https://pokemoncard.co.kr/cards/0.png");
    expect(listImageSrc(deck({ deck_no: "001", image_url: "https://www.pokemon-card.com/assets/images/card_images/a.png", image_status: "표시" }))).toBeNull();
    expect(listImageSrc(item)).toBe("https://pokemoncard.co.kr/cards/representative.png");

    const page = renderToStaticMarkup(
      <MemoryRouter initialEntries={["/?type=psychic&card=MC-562"]}>
        <DeckListPage />
      </MemoryRouter>,
    );
    expect(page).toContain('href="/deck/019"');
    expect(page).toContain('href="/deck/049"');
    expect(page).toContain("해피너스 ex");
    expect(page).not.toContain('href="/deck/001"');
    expect(page).not.toContain("<img ");
    expect(page.match(/<img /g) ?? []).toHaveLength(0);
  });

  it("필터 파일에 일본어와 일본판 주소가 없다", () => {
    const text = JSON.stringify(generatedFilters);
    expect(text).not.toMatch(/[\u3040-\u30ff]/);
    expect(text).not.toContain("pokemon-card.com");
    expect(text).not.toContain("name_ja");
  });
});
