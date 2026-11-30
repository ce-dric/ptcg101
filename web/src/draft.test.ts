import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { clearDraft, readDraft, writeDraft } from "./draft";

function memory() {
  const values = new Map<string, string>();
  return {
    getItem: (key: string) => values.get(key) ?? null,
    setItem: (key: string, value: string) => values.set(key, value),
    removeItem: (key: string) => values.delete(key),
  };
}

describe("draft", () => {
  it("keeps a quantity draft in storage and does not touch deck codes", () => {
    const codes = new URL("../../data/deck_codes.json", import.meta.url);
    const before = readFileSync(codes, "utf8");
    const storage = memory();
    writeDraft(storage, "019", { "MC-562": 2, bad: 1.5 });
    expect(readDraft(storage, "019")).toEqual({ "MC-562": 2 });
    clearDraft(storage, "019");
    expect(readDraft(storage, "019")).toEqual({});
    expect(readFileSync(codes, "utf8")).toBe(before);
    expect(before.trim()).toBe("[]");
  });
});
