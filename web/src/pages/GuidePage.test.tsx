import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import GuidePage from "./GuidePage";

describe("GuidePage", () => {
  it("links to the Korean official sites and shows no card image", () => {
    const html = renderToStaticMarkup(
      <MemoryRouter>
        <GuidePage />
      </MemoryRouter>,
    );
    expect(html).toContain("https://pokemoncard.co.kr/recipe/intro");
    expect(html).toContain("https://pokemoncard.co.kr");
    expect(html).toContain("카드 효과는 여기서 설명하지 않습니다");
    expect(html).not.toContain("<img");
    expect(html).not.toContain("pokemon-card.com");
    expect(html).not.toContain("i5gN-4zgN-7UdU-lpVO");
    expect(html).not.toMatch(/[\u3040-\u30ff\u4e00-\u9fff]/);
  });
});
