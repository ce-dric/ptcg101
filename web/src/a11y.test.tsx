import { readFileSync } from "node:fs";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { DeckListItem } from "./pages/DeckListPage";
import DeckListPage from "./pages/DeckListPage";
import { DeckDetail } from "./pages/DeckPage";
import type { PublicDeck } from "./types";

function deck(partial: Partial<PublicDeck> & Pick<PublicDeck, "deck_no">): PublicDeck {
  return {
    series: "MC",
    featured_pokemon: [],
    total_cards: 60,
    kr_deck_code: null,
    jp_source: "https://www.pokemon-card.com/ex/mc/list/019",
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

function channel(value: number): number {
  const ratio = value / 255;
  return ratio <= 0.04045 ? ratio / 12.92 : ((ratio + 0.055) / 1.055) ** 2.4;
}

function contrast(fg: number[], bg: number[]): number {
  const luminance = (rgb: number[]) => 0.2126 * channel(rgb[0]) + 0.7152 * channel(rgb[1]) + 0.0722 * channel(rgb[2]);
  const lighter = Math.max(luminance(fg), luminance(bg));
  const darker = Math.min(luminance(fg), luminance(bg));
  return (lighter + 0.05) / (darker + 0.05);
}

describe("접근성", () => {
  it("검색에 보이는 이름이 있고 키보드로 상세와 검증 전 안내까지 이어진다", () => {
    const page = renderToStaticMarkup(
      <MemoryRouter>
        <DeckListPage />
      </MemoryRouter>,
    );
    expect(page).toContain('for="deck-query"');
    expect(page).toContain("덱 번호 또는 대표 포켓몬");
    expect(page.indexOf('id="deck-query"')).toBeGreaterThan(page.indexOf('for="deck-query"'));
    expect(page.indexOf('href="/deck/019"')).toBeGreaterThan(page.indexOf('id="deck-query"'));

    const pending = renderToStaticMarkup(
      <MemoryRouter>
        <DeckDetail deck={deck({ deck_no: "019" })} />
      </MemoryRouter>,
    );
    expect(pending).toContain("검증 전");
    expect(pending).not.toContain("덱 코드 복사");
    expect(pending).not.toContain("i5gN-4zgN-7UdU-lpVO");

    const verified = renderToStaticMarkup(
      <MemoryRouter>
        <DeckDetail
          deck={deck({
            deck_no: "019",
            verification_status: "verified",
            verification_label: "검증됨",
            kr_deck_code: "ABCD-EFGH-IJKL-MNOP",
          })}
        />
      </MemoryRouter>,
    );
    expect(verified).toContain("덱 코드 복사");
    expect(verified).not.toMatch(/[\u3040-\u30ff]/);
  });

  it("카드 이미지 대체 텍스트는 한국어 이름이고 없으면 준비 중이다", () => {
    const named = renderToStaticMarkup(
      <MemoryRouter>
        <DeckListItem
          deck={deck({
            deck_no: "019",
            featured_pokemon: ["해피너스 ex"],
            image_url: "https://pokemoncard.co.kr/cards/representative.png",
            image_status: "표시",
          })}
        />
      </MemoryRouter>,
    );
    expect(named).toContain('alt="해피너스 ex"');

    const unnamed = renderToStaticMarkup(
      <MemoryRouter>
        <DeckListItem
          deck={deck({
            deck_no: "019",
            image_url: "https://pokemoncard.co.kr/cards/representative.png",
            image_status: "표시",
          })}
        />
      </MemoryRouter>,
    );
    expect(unnamed).toContain('alt="준비 중"');

    const japanese = renderToStaticMarkup(
      <MemoryRouter>
        <DeckListItem
          deck={deck({
            deck_no: "019",
            image_url: "https://www.pokemon-card.com/assets/images/card_images/a.png",
            image_status: "표시",
          })}
        />
      </MemoryRouter>,
    );
    expect(japanese).not.toContain("<img ");
    expect(japanese).not.toContain("name_ja");
  });

  it("포커스가 보이고 본문 색은 배경과 4.5:1 이상이다", () => {
    const css = readFileSync(new URL("./index.css", import.meta.url), "utf8");
    expect(css).toContain(":focus-visible");
    expect(css).toContain("outline: 2px solid var(--color-ink)");
    const sources = [
      readFileSync(new URL("./pages/DeckListPage.tsx", import.meta.url), "utf8"),
      readFileSync(new URL("./pages/DeckPage.tsx", import.meta.url), "utf8"),
      readFileSync(new URL("./SiteFooter.tsx", import.meta.url), "utf8"),
      readFileSync(new URL("./SiteHeader.tsx", import.meta.url), "utf8"),
    ].join("\n");
    expect(sources).not.toContain("text-ink/60");

    const paper = [0xf3, 0xee, 0xe4];
    const card = [0xff, 0xfd, 0xf8];
    const ink = [0x1c, 0x19, 0x15];
    const stamp = [0x9a, 0x34, 0x12];
    const quietOnPaper = [93, 89, 83];
    const tooLightOnPaper = [114, 110, 104];
    expect(contrast(ink, paper)).toBeGreaterThanOrEqual(4.5);
    expect(contrast(ink, card)).toBeGreaterThanOrEqual(4.5);
    expect(contrast(stamp, paper)).toBeGreaterThanOrEqual(4.5);
    expect(contrast(stamp, card)).toBeGreaterThanOrEqual(4.5);
    expect(contrast([255, 255, 255], stamp)).toBeGreaterThanOrEqual(4.5);
    expect(contrast(quietOnPaper, paper)).toBeGreaterThanOrEqual(4.5);
    expect(contrast(tooLightOnPaper, paper)).toBeLessThan(4.5);
  });
});
