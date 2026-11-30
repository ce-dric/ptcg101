import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import ComparePage from "./ComparePage";

describe("ComparePage", () => {
  it("shows an empty difference for the same deck and a Korean difference for another", () => {
    const same = renderToStaticMarkup(
      <MemoryRouter initialEntries={["/compare?a=019&b=019"]}>
        <ComparePage />
      </MemoryRouter>,
    );
    expect(same).toContain("차이가 없습니다.");
    expect(same).toContain("검증 전");
    expect(same).not.toContain("<img");

    const different = renderToStaticMarkup(
      <MemoryRouter initialEntries={["/compare?a=19&b=1"]}>
        <ComparePage />
      </MemoryRouter>,
    );
    expect(different).toContain("해피너스 ex");
    expect(different).toContain("왼쪽");
    expect(different).not.toContain("차이가 없습니다.");
    expect(different).not.toMatch(/[\u3040-\u30ff\u4e00-\u9fff]/);
    expect(different).not.toContain("pokemon-card.com");
    expect(different).not.toContain("i5gN-4zgN-7UdU-lpVO");
  });
});
