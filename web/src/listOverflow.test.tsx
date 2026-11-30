import { existsSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import puppeteer, { type Browser } from "puppeteer-core";
import { createServer, type ViteDevServer } from "vite";
import { afterAll, beforeAll, describe, expect, it } from "vitest";

function chromePath(): string {
  const candidates = [
    process.env.CHROME_PATH,
    "/usr/bin/google-chrome-stable",
    "/usr/bin/google-chrome",
    "/usr/local/bin/google-chrome",
    "/usr/bin/chromium",
  ];
  for (const candidate of candidates) {
    if (candidate && existsSync(candidate)) return candidate;
  }
  const found = spawnSync(
    "bash",
    ["-lc", "command -v google-chrome || command -v chromium || true"],
    { encoding: "utf8" },
  ).stdout.trim();
  if (found) return found;
  throw new Error("Chrome이 없어 320px 목록을 재지 못합니다.");
}

describe("목록 가로 넘침", () => {
  let server: ViteDevServer;
  let browser: Browser;
  let base = "";

  beforeAll(async () => {
    const root = fileURLToPath(new URL("..", import.meta.url));
    server = await createServer({
      configFile: fileURLToPath(new URL("../vite.config.ts", import.meta.url)),
      root,
      server: { host: "127.0.0.1", port: 4188, strictPort: true },
      logLevel: "error",
    });
    await server.listen();
    const address = server.httpServer?.address();
    const port = typeof address === "object" && address ? address.port : 4188;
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

  it.each([320, 768])("%ipx에서 목록 문서는 가로로 넘치지 않는다", async (width) => {
    const page = await browser.newPage();
    await page.setViewport({ width, height: 800 });
    await page.goto(base + "/", { waitUntil: "domcontentloaded" });
    await page.waitForSelector("h1");
    await page.evaluate(() => document.fonts.ready);
    const result = await page.evaluate(() => {
      const row = (label: string) => {
        const element = document.querySelector(`[aria-label="${label}"]`);
        if (!(element instanceof HTMLElement)) return null;
        const box = element.getBoundingClientRect();
        return {
          scroll: element.scrollWidth - element.clientWidth,
          right: box.right,
          left: box.left,
        };
      };
      return {
        overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
        width: document.documentElement.clientWidth,
        types: row("포켓몬 타입"),
        keys: row("주요 카드"),
        images: document.querySelectorAll("img").length,
        text: document.body.innerText,
      };
    });
    expect(result.overflow).toBeLessThanOrEqual(0);
    expect(result.types).not.toBeNull();
    expect(result.keys).not.toBeNull();
    expect(result.types?.right).toBeLessThanOrEqual(result.width + 1);
    expect(result.keys?.right).toBeLessThanOrEqual(result.width + 1);
    expect(result.keys?.scroll).toBeGreaterThan(0);
    expect(result.images).toBe(0);
    expect(result.text).not.toContain("i5gN-4zgN-7UdU-lpVO");
    expect(result.text).not.toMatch(/[\u3040-\u30ff]/);
    await page.close();
  }, 30000);

  it("320px 상세는 가로로 넘치지 않는다", async () => {
    const page = await browser.newPage();
    await page.setViewport({ width: 320, height: 800 });
    await page.goto(base + "/deck/019", { waitUntil: "domcontentloaded" });
    await page.waitForSelector("h1");
    await page.evaluate(() => document.fonts.ready);
    const overflow = await page.evaluate(
      () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
    );
    expect(overflow).toBeLessThanOrEqual(0);
    await page.close();
  }, 30000);
});
