import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import SiteFooter from "./SiteFooter";
import { ERROR_REPORT_URL, PHOTO_REPORT_URL } from "./notice";

describe("비공식 안내", () => {
  it("기존 비공식 문단을 유지하고 제보 템플릿만 연결한다", () => {
    const markup = renderToStaticMarkup(<SiteFooter />);
    expect(markup).toContain("포켓몬코리아와 무관한 비공식 팬 프로젝트입니다.");
    expect(markup).toContain("포켓몬 컴퍼니의 공식 사이트가 아닙니다.");
    expect(markup).toContain(ERROR_REPORT_URL);
    expect(markup).toContain(PHOTO_REPORT_URL);
    expect(markup).toContain("일본판 이미지는 받지 않습니다");
    expect(markup).not.toContain("<input");
    expect(markup).not.toContain('type="file"');
  });
});
