import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { cardTitle } from "./deckDetail";
import { koreanCardName, readUiLang } from "./locale";
import DeckListPage from "./pages/DeckListPage";
import { DeckDetail } from "./pages/DeckPage";
import SiteFooter from "./SiteFooter";
import SiteHeader from "./SiteHeader";
import type { PublicCard, PublicDeck } from "./types";

function card(partial: Partial<PublicCard> & Pick<PublicCard, "card_id">): PublicCard {
  return {
    collection_no: "562/742",
    name_ko: null,
    name_status: "준비 중",
    category: "포켓몬",
    quantity: 1,
    image_url: "https://www.pokemon-card.com/assets/images/card_images/a.png",
    image_status: "표시",
    image_source: null,
    image_permission: "official",
    ...partial,
  };
}

function deck(partial: Partial<PublicDeck>): PublicDeck {
  return {
    deck_no: "019",
    series: "MC",
    featured_pokemon: ["해피너스 ex"],
    total_cards: 60,
    kr_deck_code: null,
    jp_source: null,
    verification_status: "pending",
    verification_label: "검증 전",
    category_counts: { 포켓몬: 1, 트레이너스: 0, 에너지: 0, 미분류: 0 },
    cards: [],
    summary_ko: null,
    image_url: null,
    image_status: "준비 중",
    ...partial,
  };
}

describe("다국어 UI", () => {
  it("기본 언어는 한국어이고 머리글에 가나 문자가 없다", () => {
    expect(readUiLang(null)).toBe("ko");
    expect(readUiLang("fairy")).toBe("ko");
    const markup = renderToStaticMarkup(
      <MemoryRouter>
        <SiteHeader />
      </MemoryRouter>,
    );
    expect(markup).toContain("카드명과 이미지는 언어를 바꿔도 한국판만 보여 줍니다.");
    expect(markup).toContain('aria-pressed="true"');
    expect(markup).not.toMatch(/[\u3040-\u30ff]/);
  });

  it("언어를 바꿔도 카드명은 한국판이다", () => {
    const named = card({ card_id: "MC-562", name_ko: "해피너스 ex", quantity: 2 }) as PublicCard & {
      name_ja: string;
    };
    named.name_ja = "ハピナスex";
    const missing = card({ card_id: "MC-000" }) as PublicCard & { name_ja: string };
    missing.name_ja = "ピカチュウ";

    expect(koreanCardName(named)).toBe("해피너스 ex");
    expect(koreanCardName(missing)).toBe("준비 중");
    expect(cardTitle(named)).toBe("해피너스 ex ×2");
    expect(cardTitle(missing)).toBe("준비 중 ×1");

    for (const lang of ["ja", "en"] as const) {
      const markup = renderToStaticMarkup(
        <MemoryRouter initialEntries={[`/deck/019?lang=${lang}`]}>
          <SiteHeader />
          <DeckDetail deck={deck({ cards: [named, missing] })} />
          <SiteFooter />
        </MemoryRouter>,
      );
      expect(markup).toContain("해피너스 ex ×2");
      expect(markup).toContain("준비 중 ×1");
      expect(markup).not.toContain("ハピナス");
      expect(markup).not.toContain("ピカチュウ");
      expect(markup).not.toContain("name_ja");
      expect(markup).not.toContain("pokemon-card.com");
      expect(markup).not.toContain("<img ");
      expect(markup).toContain("포켓몬코리아와 무관한 비공식 팬 프로젝트입니다.");
      if (lang === "ja") expect(markup).toContain("カード名と画像は、言語を変えても韓国版だけです。");
      if (lang === "en") expect(markup).toContain("Card names and images stay Korean in every language.");
    }

    const list = renderToStaticMarkup(
      <MemoryRouter initialEntries={["/?lang=ja"]}>
        <SiteHeader />
        <DeckListPage />
      </MemoryRouter>,
    );
    expect(list).toContain("해피너스 ex");
    expect(list).toContain("カード名と画像は、言語を変えても韓国版だけです。");
    expect(list).not.toContain("ハピナス");
    expect(list).not.toMatch(/name_ja/);
  });
});
