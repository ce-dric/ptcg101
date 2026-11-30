import { describe, expect, it } from "vitest";
import { readOwned, writeOwned } from "./owned";

function memory() {
  const values = new Map<string, string>();
  return {
    getItem: (key: string) => values.get(key) ?? null,
    setItem: (key: string, value: string) => values.set(key, value),
  };
}

describe("owned", () => {
  it("keeps checked card ids in local storage", () => {
    const storage = memory();
    writeOwned(storage, "019", ["MC-562", "MC-562"]);
    expect(readOwned(storage, "019")).toEqual(["MC-562"]);
  });
});
