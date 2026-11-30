import { existsSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import puppeteer, { type Browser } from "puppeteer-core";
import { createServer, type ViteDevServer } from "vite";
import { afterAll, beforeAll, describe, expect, it } from "vitest";

function chromePath(): string {
  const candidates = [process.env.CHROME_PATH, "/usr/local/bin/google-chrome", "/usr/bin/google-chrome", "/usr/bin/chromium"];
  for (const candidate of candidates) {
    if (candidate && existsSync(candidate)) return candidate;
  }
  const found = spawnSync("bash", ["-lc", "command -v google-chrome || command -v chromium || true"], {
    encoding: "utf8",
  }).stdout.trim();
  if (found) return found;
  throw new Error("Chrome이 없어 보유 체크를 확인하지 못합니다.");
}

describe("보유 체크", () => {
  let server: ViteDevServer;
  let browser: Browser;
  let base = "";

  beforeAll(async () => {
    const root = fileURLToPath(new URL("..", import.meta.url));
    server = await createServer({
      configFile: fileURLToPath(new URL("../vite.config.ts", import.meta.url)),
      root,
      server: { host: "127.0.0.1", port: 4192, strictPort: true },
      logLevel: "error",
    });
    await server.listen();
    const address = server.httpServer?.address();
    const port = typeof address === "object" && address ? address.port : 4192;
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

  it("새로고침 뒤에도 체크가 남고 서버로 보유 정보를 보내지 않는다", async () => {
    const page = await browser.newPage();
    const urls: string[] = [];
    page.on("request", (request) => urls.push(request.url()));
    await page.setViewport({ width: 320, height: 800 });
    await page.goto(`${base}/deck/019`, { waitUntil: "domcontentloaded" });
    await page.waitForSelector("#owned-MC-562");
    await page.click("#owned-MC-562");
    await page.reload({ waitUntil: "domcontentloaded" });
    await page.waitForSelector("#owned-MC-562");
    const checked = await page.$eval("#owned-MC-562", (input) => (input as HTMLInputElement).checked);
    expect(checked).toBe(true);
    expect(urls.every((url) => url.startsWith(base))).toBe(true);
    await page.close();
  }, 30000);
});
