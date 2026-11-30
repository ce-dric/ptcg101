import { useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import DocumentMeta from "../DocumentMeta";
import { useUiLanguage } from "../LocaleProvider";
import { decks } from "../decks";
import { displayCardName } from "../locale";
import { filterDeckList, listImageSrc, presentMainCards, presentTypes } from "../listFilters";
import { confirmedNames } from "../search";
import { homeMeta } from "../seo";
import type { DeckKind, PublicDeck } from "../types";

const KINDS: { id: DeckKind; label: string }[] = [
  { id: "all", label: "전체 덱" },
  { id: "ex", label: "포켓몬 ex" },
  { id: "mega", label: "메가진화 ex" },
];

function readKind(value: string | null): DeckKind {
  if (value === "ex" || value === "mega") return value;
  return "all";
}

const chipClass = (selected: boolean) =>
  `shrink-0 min-h-11 rounded-full border px-3 text-sm ${
    selected ? "border-stamp bg-stamp text-white" : "border-line bg-card text-ink"
  }`;

export function DeckListItem({ deck }: { deck: PublicDeck }) {
  const language = useUiLanguage();
  const image = listImageSrc(deck);
  const names = confirmedNames(deck)
    .map((name) => displayCardName(name, language))
    .filter((name) => name !== "준비 중");
  const name = names.length > 0 ? names.slice(0, 2).join(", ") : "대표 포켓몬 준비 중";
  const alt = names.length > 0 ? names.slice(0, 2).join(", ") : "준비 중";
  return (
    <Link to={`/deck/${deck.deck_no}`} className="flex w-full min-w-0 gap-3 rounded-md border border-line bg-card p-3">
      {image ? (
        <img src={image} alt={alt} className="h-24 w-16 shrink-0 rounded-sm object-cover" />
      ) : (
        <span className="flex h-24 w-16 shrink-0 items-center justify-center rounded-sm border border-dashed border-line text-center text-xs">
          준비 중
        </span>
      )}
      <span className="min-w-0">
        <span className="block font-bold">No.{deck.deck_no}</span>
        <span className="mt-1 block truncate text-sm">{name}</span>
        <span className="mt-2 block text-xs text-ink/70">
          {deck.verification_label} · {deck.total_cards}장
        </span>
      </span>
    </Link>
  );
}

export default function DeckListPage() {
  const [params, setParams] = useSearchParams();
  const [query, setQuery] = useState(params.get("q") ?? "");
  const kind = readKind(params.get("kind"));
  const type = params.get("type");
  const card = params.get("card");
  const types = presentTypes();
  const mainCards = presentMainCards();
  const shown = useMemo(
    () => filterDeckList(decks, query, kind, type, card),
    [query, kind, type, card],
  );

  function writeParams(next: { query?: string; kind?: DeckKind; type?: string | null; card?: string | null }) {
    const following = new URLSearchParams(params);
    const nextQuery = next.query ?? query;
    const nextKind = next.kind ?? kind;
    const nextType = next.type === undefined ? type : next.type;
    const nextCard = next.card === undefined ? card : next.card;
    if (nextQuery) following.set("q", nextQuery);
    else following.delete("q");
    if (nextKind !== "all") following.set("kind", nextKind);
    else following.delete("kind");
    if (nextType) following.set("type", nextType);
    else following.delete("type");
    if (nextCard) following.set("card", nextCard);
    else following.delete("card");
    setParams(following, { replace: true });
  }

  return (
    <main className="mx-auto w-full min-w-0 max-w-5xl overflow-x-clip px-4 py-6">
      <DocumentMeta meta={homeMeta()} />
      <h1 className="text-xl font-bold">나의 첫 번째 덱을 찾아보세요.</h1>
      <p className="mt-2 text-sm text-ink/70">
        MEGA 스타트 덱 100 배틀컬렉션 No.001~101. 대표 포켓몬 이름이 없으면 준비 중으로 둡니다.
      </p>
      <p className="mt-2 text-sm">
        <Link to="/compare" className="underline">
          두 덱 비교
        </Link>
        <span aria-hidden="true"> · </span>
        <Link to="/cards" className="underline">
          카드 이름으로 덱 찾기
        </Link>
        <span aria-hidden="true"> · </span>
        <Link to="/guide" className="underline">
          입문 가이드
        </Link>
      </p>

      <form className="mt-5" role="search" onSubmit={(event) => event.preventDefault()}>
        <label htmlFor="deck-query" className="block text-sm font-bold">
          덱 번호 또는 대표 포켓몬
        </label>
        <input
          id="deck-query"
          value={query}
          onChange={(event) => {
            setQuery(event.target.value);
            writeParams({ query: event.target.value });
          }}
          inputMode="search"
          placeholder="예: 019"
          className="mt-2 w-full rounded-md border border-line bg-card px-3 py-3 text-base"
        />
      </form>

      <div className="mt-4 flex min-w-0 max-w-full gap-2 overflow-x-auto p-1" role="group" aria-label="덱 종류">
        {KINDS.map((item) => (
          <button
            key={item.id}
            type="button"
            aria-pressed={kind === item.id}
            onClick={() => writeParams({ kind: item.id })}
            className={`shrink-0 rounded-full border px-3 py-2 text-sm ${
              kind === item.id
                ? "border-stamp bg-stamp text-white"
                : "border-line bg-card text-ink"
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>
      <div className="mt-3 flex min-w-0 max-w-full gap-2 overflow-x-auto p-1" role="group" aria-label="포켓몬 타입">
        <button type="button" aria-pressed={!type} onClick={() => writeParams({ type: null })} className={chipClass(!type)}>
          모든 타입
        </button>
        {types.map((item) => (
          <button
            key={item.id}
            type="button"
            aria-pressed={type === item.id}
            onClick={() => writeParams({ type: item.id })}
            className={chipClass(type === item.id)}
          >
            {item.label}
          </button>
        ))}
      </div>
      <div className="mt-3 flex min-w-0 max-w-full gap-2 overflow-x-auto p-1" role="group" aria-label="주요 카드">
        <button type="button" aria-pressed={!card} onClick={() => writeParams({ card: null })} className={chipClass(!card)}>
          모든 주요 카드
        </button>
        {mainCards.map((item) => (
          <button
            key={item.id}
            type="button"
            aria-pressed={card === item.id}
            onClick={() => writeParams({ card: item.id })}
            className={chipClass(card === item.id)}
          >
            {item.label}
          </button>
        ))}
      </div>
      <p className="mt-2 text-xs text-ink/70">
        타입과 주요 카드는 저장된 값만 보여 줍니다. ex와 메가진화는 한국판 이름이 있을 때만 나눕니다.
      </p>

      <p className="mt-4 text-sm">{shown.length}개</p>
      {shown.length === 0 ? (
        <p className="mt-6 rounded-md border border-line bg-card px-4 py-6 text-sm">
          해당하는 덱이 없습니다. 한국판 카드명이 준비 중이면 번호로 찾아 주세요.
        </p>
      ) : (
        <ul className="mt-3 grid min-w-0 grid-cols-1 gap-3 sm:grid-cols-2">
          {shown.map((deck) => (
            <li key={deck.deck_no} className="min-w-0">
              <DeckListItem deck={deck} />
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
