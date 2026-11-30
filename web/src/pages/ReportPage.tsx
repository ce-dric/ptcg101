import { Link } from "react-router-dom";
import DocumentMeta from "../DocumentMeta";
import { ERROR_REPORT_URL, PHOTO_REPORT_URL } from "../notice";
import { SHARE_IMAGE_URL, type PageMeta } from "../seo";

const meta: PageMeta = {
  title: "제보 안내 | 포켓몬 카드 게임의 시작",
  description: "카드명, 장수, 덱 코드의 오류와 한국판 실물 사진 제보 방법을 안내합니다. 일본판 이미지는 받지 않습니다.",
  image: SHARE_IMAGE_URL,
  imageAlt: "한국판 카드 이미지는 준비 중입니다",
  jsonLd: {
    "@context": "https://schema.org",
    "@type": "WebPage",
    name: "제보 안내",
    inLanguage: "ko",
    description: "오류와 한국판 실물 사진 제보 방법입니다. 일본판 이미지는 받지 않습니다.",
  },
};

export default function ReportPage() {
  return (
    <main className="mx-auto w-full min-w-0 max-w-5xl overflow-x-clip px-4 py-6">
      <DocumentMeta meta={meta} />
      <Link to="/" className="inline-flex min-h-11 items-center text-sm text-stamp">
        목록으로
      </Link>
      <h1 className="mt-4 text-xl font-bold">제보 안내</h1>
      <p className="mt-2 text-sm">
        카드명, 장수, 덱 코드가 다르면 오류 제보 템플릿에 적어 주세요. 한국판 실물 사진은 카드 사진 제보 템플릿에 적어
        주세요.
      </p>
      <p className="mt-3 text-sm">이 화면에는 사진을 올리는 칸이 없습니다. 일본판 이미지는 제보 대상이 아닙니다.</p>
      <ul className="mt-4 space-y-1 text-sm">
        <li>
          <a className="inline-flex min-h-11 items-center text-stamp underline" href={ERROR_REPORT_URL}>
            오류 제보
          </a>
        </li>
        <li>
          <a className="inline-flex min-h-11 items-center text-stamp underline" href={PHOTO_REPORT_URL}>
            카드 사진 제보
          </a>
        </li>
      </ul>
    </main>
  );
}
