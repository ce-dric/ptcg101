import { existsSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import puppeteer, { type Browser } from "puppeteer-core";
import { createServer, type ViteDevServer } from "vite";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import generated from "./generated/decks.json";
import { DeckDetail } from "./pages/DeckPage";
import type { PublicDeck } from "./types";

const VIEWPORTS = [320, 768] as const;
const MOCK_CODE = "i5gN-4zgN-7UdU-lpVO";

function chromePath(): string {
  const candidates = [
    process.env.CHROME_PATH,
    "/usr/bin/google-chrome-stable",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
  ];
  for (const candidate of candidates) {
    if (candidate && existsSync(candidate)) return candidate;
  }
  const found = spawnSync("bash", ["-lc", "command -v google-chrome-stable || command -v google-chrome || command -v chromium || true"], {
    encoding: "utf8",
  }).stdout.trim();
  if (found) return found;
  throw new Error("Chrome이 없어 320px와 768px를 재지 못합니다.");
}

function deck019(): PublicDeck {
  const item = (generated as { decks: PublicDeck[] }).decks.find((entry) => entry.deck_no === "019");
  if (!item) throw new Error("019가 없습니다.");
  return item;
}

describe("모바일 상세", () => {
  let server: ViteDevServer;
  let browser: Browser;
  let base = "";

  beforeAll(async () => {
    const root = fileURLToPath(new URL("..", import.meta.url));
    server = await createServer({
      configFile: fileURLToPath(new URL("../vite.config.ts", import.meta.url)),
      root,
      server: { host: "127.0.0.1", port: 4186, strictPort: true },
      logLevel: "error",
    });
    await server.listen();
    const address = server.httpServer?.address();
    const port = typeof address === "object" && address ? address.port : 4186;
    base = `http://127.0.0.1:${port}`;
    browser = await puppeteer.launch({
      executablePath: chromePath(),
      headless: true,
      args: ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"],
    });
  }, 30000);

  afterAll(async () => {
    await browser?.close();
    await server?.close();
  });

  it.each(VIEWPORTS)("%ipx에서 검증 전 상세가 가로로 넘치지 않는다", async (width) => {
    const item = deck019();
    const page = await browser.newPage();
    await page.setViewport({ width, height: 800 });
    await page.goto(`${base}/deck/019`, { waitUntil: "domcontentloaded" });
    await page.waitForSelector("h1");
    await page.evaluate(() => document.fonts.ready);
    const result = await page.evaluate(() => ({
      overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
      text: document.body.innerText,
      images: [...document.querySelectorAll("img")].map((img) => img.getAttribute("src") ?? ""),
      copy: [...document.querySelectorAll("button")].some((button) => button.textContent?.includes("덱 코드 복사")),
    }));
    expect(result.overflow).toBeLessThanOrEqual(0);
    expect(result.text).toContain(`DECK No.${item.deck_no}`);
    expect(result.text).toContain(item.featured_pokemon.join(", "));
    expect(result.text).toContain(`${item.category_counts.포켓몬}장`);
    expect(result.text).toContain(`${item.category_counts.트레이너스}장`);
    expect(result.text).toContain(`${item.category_counts.에너지}장`);
    expect(result.text).toContain(`${item.category_counts.미분류}장`);
    const named = item.cards.find((card) => card.name_ko && card.collection_no);
    expect(named?.name_ko).toBeTruthy();
    expect(result.text).toContain(`${named?.name_ko} ×${named?.quantity}`);
    expect(result.text).toContain(named?.collection_no ?? "");
    expect(result.text).toContain(item.verification_label || "검증 전");
    expect(result.copy).toBe(false);
    expect(result.text).not.toContain(MOCK_CODE);
    expect(result.text).not.toMatch(/[\u3040-\u30ff]/);
    expect(result.images).toHaveLength(0);
    expect(result.images.join(" ")).not.toMatch(/pokemon-card\.com|pokecahack\.com/);
    expect(result.text).toContain("준비 중");
    await page.close();
  }, 30000);

  it.each(VIEWPORTS)("%ipx에서 복사 버튼의 터치 높이는 44px 이상이다", async (width) => {
    const item = deck019();
    const verified: PublicDeck = {
      ...item,
      verification_status: "verified",
      verification_label: "검증됨",
      kr_deck_code: "ABCD-EFGH-IJKL-MNOP",
    };
    const markup = renderToStaticMarkup(
      <MemoryRouter>
        <DeckDetail deck={verified} />
      </MemoryRouter>,
    );
    const page = await browser.newPage();
    await page.setViewport({ width, height: 800 });
    await page.setContent(
      `<!doctype html><html lang="ko"><head><meta name="viewport" content="width=device-width, initial-scale=1"><link rel="stylesheet" href="${base}/src/index.css"></head><body>${markup}</body></html>`,
      { waitUntil: "load" },
    );
    await page.evaluate(() => document.fonts.ready);
    const result = await page.evaluate(() => {
      const button = [...document.querySelectorAll("button")].find((item) => item.textContent?.includes("덱 코드 복사"));
      const rect = button?.getBoundingClientRect();
      return {
        overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
        height: rect?.height ?? 0,
        text: document.body.innerText,
      };
    });
    expect(result.height).toBeGreaterThanOrEqual(44);
    expect(result.overflow).toBeLessThanOrEqual(0);
    expect(result.text).toContain("덱 코드 복사");
    expect(result.text).not.toContain(MOCK_CODE);
    expect(result.text).not.toMatch(/[\u3040-\u30ff]/);
    await page.close();
  }, 30000);
});
