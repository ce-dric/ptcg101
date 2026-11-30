import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { applyShell, deckMeta, homeMeta, robotsTxt, sitemapXml } from "../src/seo.ts";
import type { SeoDeck } from "../src/seo.ts";

const webRoot = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const dist = resolve(webRoot, "dist");
const generated = JSON.parse(
  readFileSync(resolve(webRoot, "src/generated/decks.json"), "utf8"),
) as { decks: SeoDeck[] };
const origin = process.env.VITE_SITE_ORIGIN ?? null;
const shell = readFileSync(resolve(dist, "index.html"), "utf8");
const home = applyShell(shell, homeMeta());

writeFileSync(resolve(dist, "index.html"), home);
writeFileSync(resolve(dist, "404.html"), home);
for (const deck of generated.decks) {
  const directory = resolve(dist, "deck", deck.deck_no);
  mkdirSync(directory, { recursive: true });
  writeFileSync(resolve(directory, "index.html"), applyShell(shell, deckMeta(deck)));
}
writeFileSync(resolve(dist, "robots.txt"), robotsTxt(origin));
writeFileSync(
  resolve(dist, "sitemap.xml"),
  sitemapXml(
    generated.decks.map((deck) => deck.deck_no),
    origin,
  ),
);
