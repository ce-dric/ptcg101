import { Link, useParams } from "react-router-dom";
import { findDeck } from "../decks";
import { cardPageUrl, isPageLink, koreanImage } from "../search";

const COUNT_LABELS = ["포켓몬", "트레이너스", "에너지", "미분류"] as const;

export default function DeckPage() {
  const params = useParams();
  const deck = findDeck(params.deckNo ?? "");
  if (!deck) {
    return (
      <main className="mx-auto max-w-5xl px-4 py-8">
        <h1 className="text-xl font-bold">없는 덱입니다.</h1>
        <Link to="/" className="mt-4 inline-block text-sm text-stamp">
          목록으로
        </Link>
      </main>
    );
  }

  const image = koreanImage(deck.image_url);
  const namedCards = deck.cards.filter((card) => card.name_ko);
  const pendingQuantity =
    deck.cards.reduce((sum, card) => sum + card.quantity, 0) -
    namedCards.reduce((sum, card) => sum + card.quantity, 0);
  const names =
    deck.featured_pokemon.length > 0
      ? deck.featured_pokemon.join(", ")
      : namedCards.length > 0
        ? namedCards
            .slice(0, 2)
            .map((card) => card.name_ko)
            .join(", ")
        : "준비 중";

  return (
    <main className="mx-auto max-w-5xl px-4 py-6">
      <Link to="/" className="text-sm text-stamp">
        목록으로
      </Link>
      <p className="mt-4 text-sm text-ink/60">{deck.series}</p>
      <h1 className="text-3xl font-bold">DECK No.{deck.deck_no}</h1>
      <p className="mt-2 text-sm">{deck.verification_label}</p>
      <div className="mt-5 flex gap-4">
        {image ? (
          <img src={image} alt="" className="h-36 w-24 rounded-sm object-cover" />
        ) : (
          <span className="flex h-36 w-24 items-center justify-center rounded-sm border border-dashed border-line text-center text-sm">
            준비 중
          </span>
        )}
        <div>
          <h2 className="text-sm font-bold">대표 포켓몬</h2>
          <p className="mt-1">{names}</p>
          <p className="mt-3 text-sm text-ink/70">상품 장수 {deck.total_cards}장</p>
        </div>
      </div>
      {deck.summary_ko ? <p className="mt-5 text-sm leading-6">{deck.summary_ko}</p> : null}
      {namedCards.length > 0 ? (
        <>
          <h2 className="mt-6 text-sm font-bold">확인된 한국판 이름</h2>
          <ul className="mt-2 space-y-1 text-sm">
            {namedCards.map((card) => {
              const href = cardPageUrl(card.image_source);
              const label = `${card.name_ko} ×${card.quantity}`;
              return (
                <li key={card.card_id}>
                  {href ? (
                    <a className="text-stamp underline" href={href}>
                      {label}
                    </a>
                  ) : (
                    label
                  )}
                </li>
              );
            })}
          </ul>
        </>
      ) : null}
      {pendingQuantity > 0 ? (
        <p className="mt-3 text-sm">이름이 없는 {pendingQuantity}장은 준비 중입니다.</p>
      ) : null}
      <h2 className="mt-6 text-sm font-bold">분류별 장수</h2>
      <ul className="mt-2 grid grid-cols-2 gap-2 text-sm sm:grid-cols-4">
        {COUNT_LABELS.map((label) => (
          <li key={label} className="rounded-md border border-line bg-card px-3 py-2">
            <span className="block text-xs text-ink/60">{label}</span>
            <span className="font-bold">{deck.category_counts[label]}</span>
          </li>
        ))}
      </ul>
      <p className="mt-5 text-sm leading-6">
        한국판 카드명과 이미지가 없으면 준비 중으로 둡니다. 60장 목록과 덱 코드 복사는 상세 화면에서
        이어서 붙입니다.
      </p>
      <p className="mt-3 text-sm">
        {deck.kr_deck_code
          ? `한국 덱 코드 ${deck.kr_deck_code}`
          : "한국 덱 코드는 아직 없습니다."}
      </p>
      {isPageLink(deck.jp_source) ? (
        <p className="mt-3 text-sm">
          <a className="text-stamp underline" href={deck.jp_source}>
            일본 공식 덱 정보
          </a>
        </p>
      ) : null}
    </main>
  );
}
