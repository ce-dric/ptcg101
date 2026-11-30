import { Link } from "react-router-dom";
import DocumentMeta from "../DocumentMeta";
import { homeMeta } from "../seo";

const DECK_MAKER_URL = "https://pokemoncard.co.kr/recipe/intro";
const CARD_DB_URL = "https://pokemoncard.co.kr";

export default function GuidePage() {
  const meta = {
    ...homeMeta(),
    title: "첫 덱 고르기 | 스타트덱100",
    description: "첫 덱을 고르는 짧은 안내입니다. 카드 효과는 공식 사이트에서 확인합니다.",
  };
  return (
    <main className="mx-auto w-full min-w-0 max-w-5xl overflow-x-clip px-4 py-6">
      <DocumentMeta meta={meta} />
      <Link to="/" className="inline-flex min-h-11 items-center text-sm text-stamp">
        목록으로
      </Link>
      <h1 className="mt-4 text-xl font-bold">첫 덱을 고르는 법</h1>
      <p className="mt-3 text-sm leading-6">
        이 사이트는 비공식 팬 프로젝트입니다. 카드 효과는 여기서 설명하지 않습니다. 효과와 텍스트는 한국
        공식 카드 DB와 덱메이커에서 확인하세요.
      </p>
      <ol className="mt-4 list-decimal space-y-2 pl-5 text-sm leading-6">
        <li>목록에서 덱 번호나 대표 포켓몬 이름으로 고릅니다.</li>
        <li>이름이 준비 중이면 번호로 찾습니다. 없는 이름을 지어 넣지 않습니다.</li>
        <li>카드 이미지가 없으면 준비 중으로 둡니다. 다른 언어의 카드 사진으로 대신하지 않습니다.</li>
        <li>덱 코드는 검증된 코드만 복사합니다. 검증 전인 덱은 코드가 없습니다.</li>
      </ol>
      <ul className="mt-6 space-y-2 text-sm">
        <li>
          <a className="inline-flex min-h-11 items-center text-stamp underline" href={DECK_MAKER_URL}>
            한국 공식 덱메이커
          </a>
        </li>
        <li>
          <a className="inline-flex min-h-11 items-center text-stamp underline" href={CARD_DB_URL}>
            한국 공식 카드 DB
          </a>
        </li>
      </ul>
    </main>
  );
}
