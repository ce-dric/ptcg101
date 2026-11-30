import { useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { findCardsByKoreanName } from "../cardSearch";
import DocumentMeta from "../DocumentMeta";
import { useUiLanguage } from "../LocaleProvider";
import { decks as siteDecks } from "../decks";
import { displayCardName } from "../locale";
import { homeMeta } from "../seo";
import type { PublicDeck } from "../types";

const cardSearchMeta = {
  ...homeMeta(),
  title: "카드 이름으로 덱 찾기 | 스타트덱100",
  description: "한국판 카드명으로 그 카드가 들어 있는 스타트 덱을 찾습니다.",
};

export function CardSearch({ decks }: { decks: PublicDeck[] }) {
  const language = useUiLanguage();
  const [params, setParams] = useSearchParams();
  const initial = params.get("q") ?? "";
  const [query, setQuery] = useState(initial);
  const hits = useMemo(() => findCardsByKoreanName(decks, query), [decks, query]);

  function update(value: string) {
    setQuery(value);
    const next = new URLSearchParams(params);
    if (value.trim()) next.set("q", value);
    else next.delete("q");
    setParams(next, { replace: true });
  }

  return (
    <main className="mx-auto w-full min-w-0 max-w-5xl overflow-x-clip px-4 py-6">
      <DocumentMeta meta={cardSearchMeta} />
      <Link to="/" className="inline-flex min-h-11 items-center text-sm text-stamp">
        목록으로
      </Link>
      <h1 className="mt-4 text-xl font-bold">카드 이름으로 덱 찾기</h1>
      <p className="mt-2 text-sm text-ink/70">
        한국판 카드명으로 찾습니다. 덱 번호 검색은 목록 화면에서 합니다. 이름이 없으면 여기 나오지 않습니다.
      </p>
      <form className="mt-5" role="search" onSubmit={(event) => event.preventDefault()}>
        <label htmlFor="card-name-query" className="block text-sm font-bold">
          카드 이름
        </label>
        <input
          id="card-name-query"
          value={query}
          onChange={(event) => update(event.target.value)}
          inputMode="search"
          placeholder="예: 해피너스"
          className="mt-2 w-full rounded-md border border-line bg-card px-3 py-3 text-base"
        />
      </form>
      {!query.trim() ? (
        <p className="mt-6 text-sm">카드 이름을 입력해 주세요.</p>
      ) : hits.length === 0 ? (
        <p className="mt-6 rounded-md border border-line bg-card px-4 py-6 text-sm">해당하는 카드가 없습니다.</p>
      ) : (
        <ul className="mt-6 space-y-3">
          {hits.map((hit) => (
            <li key={hit.card_id} className="min-w-0 rounded-md border border-line bg-card px-3 py-3">
              <p className="break-words font-bold">{displayCardName(hit.name, language)}</p>
              <ul className="mt-2 space-y-1 text-sm">
                {hit.decks.map((deck) => (
                  <li key={deck.deck_no}>
                    <Link to={`/deck/${deck.deck_no}`} className="inline-flex min-h-11 items-center text-stamp underline">
                      No.{deck.deck_no}
                    </Link>
                    <span className="text-ink/70"> {deck.quantity}장</span>
                  </li>
                ))}
              </ul>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}

export default function CardSearchPage() {
  return <CardSearch decks={siteDecks} />;
}
