import { Link } from "react-router-dom";
import { ERROR_REPORT_URL, PHOTO_REPORT_URL } from "./notice";

export default function SiteFooter() {
  return (
    <footer className="border-t border-line px-4 py-8 text-sm text-ink/70">
      <div className="mx-auto max-w-5xl space-y-2">
        <p>포켓몬코리아와 무관한 비공식 팬 프로젝트입니다.</p>
        <p>포켓몬 컴퍼니의 공식 사이트가 아닙니다.</p>
        <p>카드 이름과 이미지는 한국판만 보여 줍니다. 없으면 준비 중으로 둡니다.</p>
        <p>
          카드에 출처가 있으면 그 카드 옆에 적습니다. 일본 공식 페이지는 출처 링크만 두고, 일본판 이미지는 보여 주지
          않습니다.
        </p>
        <p>
          잘못된 내용은{" "}
          <a className="text-stamp underline" href={ERROR_REPORT_URL}>
            오류 제보
          </a>
          로 알려 주세요. 한국판 실물 사진은{" "}
          <a className="text-stamp underline" href={PHOTO_REPORT_URL}>
            카드 사진 제보
          </a>
          템플릿에 적어 주세요. 사진을 올리는 칸은 없고, 일본판 이미지는 받지 않습니다.{" "}
          <Link to="/report" className="text-stamp underline">
            제보 안내
          </Link>
          에서 방법을 볼 수 있습니다.
        </p>
      </div>
    </footer>
  );
}
