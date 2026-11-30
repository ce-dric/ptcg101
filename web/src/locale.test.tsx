import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { LocaleProvider } from "./LocaleProvider";
import SiteHeader from "./SiteHeader";
import { displayCardName, uiText } from "./locale";
import { DeckListItem } from "./pages/DeckListPage";
import type { PublicDeck } from "./types";

function deck(partial: Partial<PublicDeck> & Pick<PublicDeck, "deck_no">): PublicDeck {
  return {
    series: "MC",
    featured_pokemon: ["해피너스 ex"],
    total_cards: 60,
    kr_deck_code: null,
    jp_source: null,
    verification_status: "pending",
    verification_label: "검증 전",
    category_counts: { 포켓몬: 0, 트레이너스: 0, 에너지: 0, 미분류: 60 },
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
    summary_ko: null,
    image_url: null,
    image_status: "준비 중",
    ...partial,
  };
}

describe("화면 언어", () => {
  it("언어를 바꿔도 카드명은 한국판이고 일본어 이름은 카드명으로 쓰지 않는다", () => {
    const korean = "해피너스 ex";
    const japanese = "ハピナスex";
    expect(displayCardName(korean, "ko")).toBe(korean);
    expect(displayCardName(korean, "ja")).toBe(korean);
    expect(displayCardName(japanese, "ja")).toBe("준비 중");
    expect(uiText("ja", "fanSite")).not.toBe(uiText("ko", "fanSite"));

    const markup = renderToStaticMarkup(
      <LocaleProvider initial="ja">
        <MemoryRouter>
          <SiteHeader />
          <DeckListItem deck={deck({ deck_no: "019" })} />
        </MemoryRouter>
      </LocaleProvider>,
    );
    expect(markup).toContain(uiText("ja", "fanSite"));
    expect(markup).toContain(korean);
    expect(markup).not.toContain(japanese);
    expect(markup).not.toContain("name_ja");
  });
});
