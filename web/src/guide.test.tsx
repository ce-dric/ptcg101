import { readFileSync } from "node:fs";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { CARD_DB_URL, DECK_MAKER_URL } from "./deckDetail";
import GuidePage from "./pages/GuidePage";

describe("입문 가이드", () => {
  it("공식 덱메이커와 카드 정보만 연결하고 카드 효과와 일본판 이미지는 없다", () => {
    const source = readFileSync(new URL("./pages/GuidePage.tsx", import.meta.url), "utf8");
    expect(source).not.toContain("data/guides");
    const markup = renderToStaticMarkup(
      <MemoryRouter>
        <GuidePage />
      </MemoryRouter>,
    );
    expect(markup).toContain(DECK_MAKER_URL);
    expect(markup).toContain(CARD_DB_URL);
    expect(markup).toContain("카드 효과는 적지 않습니다");
    expect(markup).toContain("일본판 카드 이미지는 보여 주지 않습니다");
    expect(markup).not.toContain("<img ");
    expect(markup).not.toContain("pokemon-card.com");
    expect(markup).not.toContain("name_ja");
    expect(markup).not.toMatch(/[\u3040-\u30ff]/);
    const external = [...markup.matchAll(/href="(https?:\/\/[^"]+)"/g)].map((match) => match[1]);
    expect(external).toEqual([DECK_MAKER_URL, CARD_DB_URL]);
  });
});
