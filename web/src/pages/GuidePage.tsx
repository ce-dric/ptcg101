import { Link } from "react-router-dom";
import { CARD_DB_URL, DECK_MAKER_URL } from "../deckDetail";
import DocumentMeta from "../DocumentMeta";
import { homeMeta } from "../seo";

const guideMeta = {
  ...homeMeta(),
  title: "입문 가이드 | 스타트덱100",
  description: "스타트 덱 100에서 첫 덱을 고르는 안내입니다. 카드 효과는 한국 공식 카드 정보에서 확인합니다.",
};

export default function GuidePage() {
  return (
    <main className="mx-auto w-full min-w-0 max-w-5xl overflow-x-clip px-4 py-6">
      <DocumentMeta meta={guideMeta} />
      <Link to="/" className="inline-flex min-h-11 items-center text-sm text-stamp">
        목록으로
      </Link>
      <h1 className="mt-4 text-xl font-bold">첫 덱 고르기</h1>
      <p className="mt-2 text-sm text-ink/70">
        이 페이지는 스타트 덱 100에서 첫 덱을 고르는 짧은 안내입니다. 카드 효과는 적지 않습니다.
      </p>
      <ol className="mt-4 list-decimal space-y-3 pl-5 text-sm">
        <li>목록에서 덱 번호나 대표 포켓몬 이름으로 덱을 엽니다. 이름이 없으면 준비 중으로 나옵니다.</li>
        <li>상세에서 기록된 카드와 장수를 확인합니다. 아직 검증 전인 덱은 그 표시가 있습니다.</li>
        <li>카드 문구와 효과는 한국 공식 카드 정보에서 확인합니다. 이 사이트는 효과를 만들지 않습니다.</li>
        <li>카드를 골라 저장하려면 한국 공식 덱메이커를 사용합니다. 이 브라우저의 장수 초안은 공식 덱 코드가 아닙니다.</li>
      </ol>
      <ul className="mt-6 space-y-1 text-sm">
        <li>
          <a className="inline-flex min-h-11 items-center break-all text-stamp underline" href={DECK_MAKER_URL}>
            한국 공식 덱메이커
          </a>
        </li>
        <li>
          <a className="inline-flex min-h-11 items-center break-all text-stamp underline" href={CARD_DB_URL}>
            한국 공식 카드 정보
          </a>
        </li>
      </ul>
      <p className="mt-4 text-sm text-ink/70">일본판 카드 이미지는 보여 주지 않습니다.</p>
    </main>
  );
}
