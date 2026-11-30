import { mkdir, readFile, writeFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const ALLOWED = new Set([
  "fire",
  "water",
  "grass",
  "lightning",
  "psychic",
  "fighting",
  "darkness",
  "metal",
  "colorless",
  "dragon",
]);

const meta = JSON.parse(await readFile(resolve(root, "data/jp/deck_meta.json"), "utf8"));
const cards = JSON.parse(await readFile(resolve(root, "data/cards.json"), "utf8"));
const names = new Map();
for (const card of cards) {
  const name = typeof card.name_ko === "string" ? card.name_ko.trim() : "";
  if (name && !/[\u3040-\u30ff]/.test(name)) names.set(card.card_id, name);
}

const decks = {};
const usedCards = new Set();
for (const deck of meta.decks) {
  const types = (deck.deck_type_ids ?? []).filter((id) => ALLOWED.has(id));
  const mainCards = (deck.main_card_ids ?? []).filter((id) => typeof id === "string" && id.length > 0);
  decks[deck.deck_no] = { types, mainCards };
  for (const id of mainCards) usedCards.add(id);
}

const cardNames = {};
for (const id of usedCards) {
  if (names.has(id)) cardNames[id] = names.get(id);
}

const payload = { decks, cardNames };
const text = JSON.stringify(payload);
if (/[\u3040-\u30ff]/.test(text) || text.includes("pokemon-card.com") || text.includes("name_ja")) {
  throw new Error("필터 데이터에 일본어나 일본판 주소가 있습니다.");
}
const out = resolve(root, "web/src/generated/filters.json");
await mkdir(dirname(out), { recursive: true });
await writeFile(out, `${JSON.stringify(payload, null, 2)}\n`);
console.log(`목록 필터 ${out}`);
