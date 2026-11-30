import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { decks } from "../decks";
import { filterDecks } from "../search";
import type { PublicCard, PublicDeck } from "../types";
import { DeckList, default as DeckListPage } from "./DeckListPage";

function card(cardId: string): PublicCard {
  return {
    card_id: cardId,
    collection_no: null,
    name_ko: null,
    name_status: "준비 중",
    category: "미분류",
    quantity: 1,
    image_url: `https://pokemoncard.co.kr/cards/${cardId}.webp`,
    image_status: "표시",
    image_source: null,
    image_permission: "granted",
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

const noop = () => undefined;

describe("DeckList", () => {
  it("requests at most one image per deck", () => {
    const sample = deck({
      deck_no: "019",
      image_url: "https://pokemoncard.co.kr/decks/019.webp",
      cards: Array.from({ length: 60 }, (_, index) => card(`MC-${index}`)),
    });
    const japanese = deck({
      deck_no: "001",
      image_url: "https://www.pokemon-card.com/assets/images/card.png",
      cards: [card("MC-562")],
    });
    const html = renderToStaticMarkup(
      <MemoryRouter>
        <DeckList
          decks={[sample, japanese]}
          query=""
          kind="all"
          type=""
          keyCard=""
          onQuery={noop}
          onKind={noop}
          onType={noop}
          onKey={noop}
        />
      </MemoryRouter>,
    );
    const images = [...html.matchAll(/<img[^>]*src="([^"]+)"/g)].map((match) => match[1]);
    expect(images).toEqual(["https://pokemoncard.co.kr/decks/019.webp"]);
    expect(html).not.toContain("pokemon-card.com");
    expect(html).not.toContain("MC-562.webp");
  });
});

describe("DeckListPage", () => {
  it("keeps the number, kind, type, and key card from the address", () => {
    const html = renderToStaticMarkup(
      <MemoryRouter
        initialEntries={["/?q=19&kind=ex&type=%EC%B4%88&key=%ED%95%B4%ED%94%BC%EB%84%88%EC%8A%A4%20ex"]}
      >
        <DeckListPage />
      </MemoryRouter>,
    );
    const expected = filterDecks(decks, "19", "ex", "초", "해피너스 ex").map((item) => item.deck_no);
    const links = [...html.matchAll(/href="\/deck\/(\d{3})"/g)].map((match) => match[1]);
    expect(expected).toContain("019");
    expect(links).toEqual(expected);
    expect(html).toContain('value="해피너스 ex"');
  });
});
