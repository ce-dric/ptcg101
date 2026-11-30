import type { PublicCard, PublicDeck } from "./types";

const FOREIGN = /[\u3040-\u30ff\uff66-\uff9d\u4e00-\u9fff]/;

export type DeckDiff = {
  card_id: string;
  name: string;
  left: number;
  right: number;
};

export function cardLabel(card: PublicCard): string {
  const name = card.name_ko?.trim() ?? "";
  if (!name || FOREIGN.test(name)) return "준비 중";
  return name;
}

export function diffDecks(left: PublicDeck, right: PublicDeck): DeckDiff[] {
  const rows = new Map<string, DeckDiff>();
  const add = (card: PublicCard, side: "left" | "right") => {
    const current = rows.get(card.card_id) ?? {
      card_id: card.card_id,
      name: "준비 중",
      left: 0,
      right: 0,
    };
    current[side] += card.quantity;
    const label = cardLabel(card);
    if (current.name === "준비 중" && label !== "준비 중") current.name = label;
    rows.set(card.card_id, current);
  };
  for (const card of left.cards) add(card, "left");
  for (const card of right.cards) add(card, "right");
  return [...rows.values()]
    .filter((row) => row.left !== row.right)
    .sort((a, b) => a.card_id.localeCompare(b.card_id));
}
