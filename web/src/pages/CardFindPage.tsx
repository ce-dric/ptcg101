import { useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import DocumentMeta from "../DocumentMeta";
import { decksWithCard } from "../cardFind";
import { decks } from "../decks";
import type { PageMeta } from "../seo";

const meta: PageMeta = {
  title: "카드로 덱 찾기 | 포켓몬 카드 게임의 시작",
  description: "한국어 카드명이 들어 있는 스타트 덱을 찾습니다. 덱 번호 검색과는 별도입니다.",
  image: "/og/text.png",
  imageAlt: "한국판 카드 이미지는 준비 중입니다",
  jsonLd: {
    "@context": "https://schema.org",
    "@type": "WebPage",
    name: "카드로 덱 찾기",
    inLanguage: "ko",
    description: "한국어 카드명이 들어 있는 스타트 덱을 찾습니다.",
  },
};

export default function CardFindPage() {
  const [params, setParams] = useSearchParams();
  const [query, setQuery] = useState(params.get("name") ?? "");
  const hits = useMemo(() => decksWithCard(decks, query), [query]);

  return (
    <main className="mx-auto w-full min-w-0 max-w-5xl overflow-x-clip px-4 py-6">
      <DocumentMeta meta={meta} />
      <Link to="/" className="inline-flex min-h-11 items-center text-sm text-stamp">
        목록으로
      </Link>
      <h1 className="mt-4 text-xl font-bold">카드로 덱 찾기</h1>
      <p className="mt-2 text-sm text-ink/70">한국어 카드명으로 그 카드가 들어 있는 덱을 찾습니다. 덱 번호는 목록에서 검색합니다.</p>
      <form className="mt-5" role="search" onSubmit={(event) => event.preventDefault()}>
        <label htmlFor="card-name" className="block text-sm font-bold">
          카드 이름
        </label>
        <input
          id="card-name"
          value={query}
          onChange={(event) => {
            const next = event.target.value;
            setQuery(next);
            const following = new URLSearchParams(params);
            if (next.trim()) following.set("name", next);
            else following.delete("name");
            setParams(following, { replace: true });
          }}
          placeholder="예: 해피너스 ex"
          className="mt-2 w-full rounded-md border border-line bg-card px-3 py-3 text-base"
        />
      </form>
      {!query.trim() ? (
        <p className="mt-4 text-sm">카드 이름을 입력하세요.</p>
      ) : hits.length === 0 ? (
        <p className="mt-4 text-sm">이 이름의 카드가 들어 있는 덱이 없습니다.</p>
      ) : (
        <ul className="mt-4 grid min-w-0 gap-3">
          {hits.map((hit) => (
            <li key={hit.deck.deck_no} className="min-w-0">
              <Link to={`/deck/${hit.deck.deck_no}`} className="block min-w-0 rounded-md border border-line bg-card p-3">
                <span className="block font-bold">No.{hit.deck.deck_no}</span>
                <span className="mt-1 block break-words text-sm">{hit.names.join(", ")}</span>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
