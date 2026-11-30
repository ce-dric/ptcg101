import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it } from "vitest";
import SiteFooter from "./SiteFooter";
import { ERROR_REPORT_URL, PHOTO_REPORT_URL } from "./notice";
import ReportPage from "./pages/ReportPage";

describe("비공식 안내", () => {
  it("기존 비공식 문단을 유지하고 제보 템플릿만 연결한다", () => {
    const markup = renderToStaticMarkup(
      <MemoryRouter>
        <SiteFooter />
      </MemoryRouter>,
    );
    expect(markup).toContain("포켓몬코리아와 무관한 비공식 팬 프로젝트입니다.");
    expect(markup).toContain("포켓몬 컴퍼니의 공식 사이트가 아닙니다.");
    expect(markup).toContain(ERROR_REPORT_URL);
    expect(markup).toContain(PHOTO_REPORT_URL);
    expect(markup).toContain('href="/report"');
    expect(markup).toContain("일본판 이미지는 받지 않습니다");
    expect(markup).not.toContain("<input");
    expect(markup).not.toContain('type="file"');

    const guide = renderToStaticMarkup(
      <MemoryRouter>
        <ReportPage />
      </MemoryRouter>,
    );
    expect(guide).toContain(ERROR_REPORT_URL);
    expect(guide).toContain(PHOTO_REPORT_URL);
    expect(guide).toContain("일본판 이미지는 제보 대상이 아닙니다.");
    expect(guide).not.toContain("<input");
    expect(guide).not.toContain('type="file"');
    expect(guide).not.toMatch(/[\u3040-\u30ff]/);
  });
});
