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
  throw new Error("Chrome이 없어 초안 새로고침을 확인하지 못합니다.");
}

describe("장수 초안", () => {
  let server: ViteDevServer;
  let browser: Browser;
  let base = "";

  beforeAll(async () => {
    const root = fileURLToPath(new URL("..", import.meta.url));
    server = await createServer({
      configFile: fileURLToPath(new URL("../vite.config.ts", import.meta.url)),
      root,
      server: { host: "127.0.0.1", port: 4190, strictPort: true },
      logLevel: "error",
    });
    await server.listen();
    const address = server.httpServer?.address();
    const port = typeof address === "object" && address ? address.port : 4190;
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

  it("새로고침 뒤에도 초안 장수가 남고 공식 코드는 만들지 않는다", async () => {
    const page = await browser.newPage();
    await page.setViewport({ width: 320, height: 800 });
    await page.goto(`${base}/deck/019`, { waitUntil: "domcontentloaded" });
    await page.waitForSelector("#draft-MC-562");
    await page.$eval("#draft-MC-562", (input) => {
      const field = input as HTMLInputElement;
      const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value")?.set;
      setter?.call(field, "3");
      field.dispatchEvent(new Event("input", { bubbles: true }));
    });
    await page.reload({ waitUntil: "domcontentloaded" });
    await page.waitForSelector("#draft-MC-562");
    const result = await page.evaluate(() => ({
      value: (document.querySelector("#draft-MC-562") as HTMLInputElement).value,
      text: document.body.innerText,
      overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    }));
    expect(result.value).toBe("3");
    expect(result.text).toContain("공식 덱 코드가 아닙니다");
    expect(result.text).not.toContain("i5gN-4zgN-7UdU-lpVO");
    expect(result.overflow).toBeLessThanOrEqual(0);
    await page.close();
  }, 30000);
});
