import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import {
  applyShell,
  deckMeta,
  headTags,
  homeMeta,
  missingDeckMeta,
  robotsTxt,
  SHARE_IMAGE_URL,
  shareImage,
  sitemapXml,
  type SeoDeck,
} from "./seo";

function deck(partial: Partial<SeoDeck> & Pick<SeoDeck, "deck_no">): SeoDeck {
  return {
    featured_pokemon: [],
    summary_ko: null,
    image_url: null,
    image_status: "준비 중",
    cards: [],
    ...partial,
  };
}

describe("공유 문구", () => {
  it("목록 제목에 스타트덱100과 슬로건이 있다", () => {
    const meta = homeMeta();
    expect(meta.title).toBe("스타트덱100 | 포켓몬 카드 게임의 시작");
    expect(meta.description).toContain("나의 첫 번째 덱을 찾아보세요");
    expect(meta.image).toBe("https://ce-dric.github.io/ptcg101/og/text.png");
    expect(headTags(meta)).not.toContain("canonical");
    expect(JSON.stringify(meta.jsonLd)).not.toContain("url");
  });

  it("019는 스타트덱100 019와 해피너스 ex 덱으로 찾힌다", () => {
    const payload = JSON.parse(
      readFileSync(new URL("./generated/decks.json", import.meta.url), "utf8"),
    ) as { decks: SeoDeck[] };
    const source = payload.decks.find((item) => item.deck_no === "019");
    expect(source).toBeTruthy();
    const meta = deckMeta(source!);
    expect(meta.title).toContain("스타트덱100 019");
    expect(meta.title).toContain("해피너스 ex 덱");
    expect(meta.description).toContain("우렁찬꼬리 ex");
    expect(meta.image).toBe("https://ce-dric.github.io/ptcg101/og/text.png");
    const html = headTags(meta);
    expect(html).not.toContain("canonical");
    expect(html).not.toContain("pokemon-card.com");
    expect(html).not.toContain("ハピナス");
    expect(html).not.toContain("i5gN");
    expect(JSON.stringify(meta.jsonLd)).toContain("해피너스 ex");
  });

  it("이름이 없는 덱은 번호만 제목에 둔다", () => {
    const meta = deckMeta(deck({ deck_no: "001" }));
    expect(meta.title).toBe("스타트덱100 001 | PTCG101");
    expect(meta.description).toContain("준비 중");
  });

  it("일본어 이름은 제목에서 뺀다", () => {
    const meta = deckMeta(
      deck({
        deck_no: "019",
        featured_pokemon: ["ハピナスex"],
        cards: [{ name_ko: "해피너스 ハピ" }],
      }),
    );
    expect(meta.title).toBe("스타트덱100 019 | PTCG101");
    expect(headTags(meta)).not.toContain("ハピ");
  });

  it("일본판 이미지와 다른 호스트는 글자 이미지로 바꾼다", () => {
    const base = deck({ deck_no: "019", featured_pokemon: ["해피너스 ex"] });
    expect(
      shareImage({
        ...base,
        image_url: "https://www.pokemon-card.com/assets/card.png",
        image_status: null,
      }).url,
    ).toBe(SHARE_IMAGE_URL);
    expect(
      shareImage({
        ...base,
        image_url: "https://example.com/card.png",
        image_status: null,
      }).url,
    ).toBe(SHARE_IMAGE_URL);
    expect(
      shareImage({
        ...base,
        image_url: "https://pokemoncard.co.kr/cards/MC_562.webp",
        image_status: null,
      }),
    ).toEqual({
      url: "https://pokemoncard.co.kr/cards/MC_562.webp",
      alt: "해피너스 ex 한국판 카드",
    });
  });

  it("없는 덱은 검색에 올리지 않는다", () => {
    expect(missingDeckMeta().robots).toBe("noindex");
  });
});

describe("도메인 없는 사이트맵", () => {
  it("도메인이 없으면 주소와 canonical을 만들지 않는다", () => {
    const xml = sitemapXml(["001", "019"], null);
    expect(xml).not.toContain("<loc>");
    expect(xml).not.toContain("https://");
    expect(robotsTxt(null)).not.toContain("Sitemap:");
    expect(robotsTxt("https://cards.example")).toContain(
      "Sitemap: https://cards.example/ptcg101/sitemap.xml",
    );
    const filled = sitemapXml(["019"], "https://cards.example/");
    expect(filled).toContain("https://cards.example/ptcg101/");
    expect(filled).toContain("https://cards.example/ptcg101/deck/019");
    expect(filled).not.toContain("https://cards.example/deck/019");
    expect(sitemapXml(["019"], "http://cards.example")).not.toContain("<loc>");
  });

  it("저장소의 robots와 sitemap은 도메인이 비어 있다", () => {
    const robots = readFileSync(new URL("../public/robots.txt", import.meta.url), "utf8");
    const sitemap = readFileSync(new URL("../public/sitemap.xml", import.meta.url), "utf8");
    const html = readFileSync(new URL("../index.html", import.meta.url), "utf8");
    expect(robots).toBe(robotsTxt(null));
    expect(sitemap).toBe(sitemapXml([], null));
    expect(html).toContain(homeMeta().title);
    expect(html).not.toContain("canonical");
    expect(html).toContain(SHARE_IMAGE_URL);
    expect(html).toContain('href="%BASE_URL%favicon.svg"');
    const favicon = readFileSync(new URL("../public/favicon.svg", import.meta.url), "utf8");
    expect(favicon).toContain("<svg");
    const png = readFileSync(new URL("../public/og/text.png", import.meta.url));
    expect(png.subarray(0, 8).toString("hex")).toBe("89504e470d0a1a0a");
  });

  it("정적 HTML의 제목 영역을 덱 문구로 바꾼다", () => {
    const shell = `<html><head><!-- ptcg101-seo:start -->\n<title>이전</title>\n<!-- ptcg101-seo:end --></head></html>`;
    const html = applyShell(shell, deckMeta(deck({ deck_no: "004" })));
    expect(html).toContain("스타트덱100 004");
    expect(html).not.toContain("<title>이전</title>");
  });
});
