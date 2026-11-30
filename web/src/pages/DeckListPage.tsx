import { useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import DocumentMeta from "../DocumentMeta";
import { decks } from "../decks";
import { confirmedNames, filterDecks, listImage, TYPE_LABELS } from "../search";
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

export function DeckList({
  decks: source,
  query,
  kind,
  type,
  keyCard,
  onQuery,
  onKind,
  onType,
  onKey,
}: {
  decks: PublicDeck[];
  query: string;
  kind: DeckKind;
  type: string;
  keyCard: string;
  onQuery: (value: string) => void;
  onKind: (value: DeckKind) => void;
  onType: (value: string) => void;
  onKey: (value: string) => void;
}) {
  const shown = useMemo(
    () => filterDecks(source, query, kind, type, keyCard),
    [source, query, kind, type, keyCard],
  );
  const types = TYPE_LABELS.filter((label) =>
    source.some((deck) => deck.types_ko?.includes(label)),
  );
  const keyCards = [...new Set(source.flatMap((deck) => deck.key_cards_ko ?? []))].sort((a, b) =>
    a.localeCompare(b, "ko"),
  );

  return (
    <main className="mx-auto max-w-5xl px-4 py-6">
      <DocumentMeta meta={homeMeta()} />
      <h1 className="text-xl font-bold">나의 첫 번째 덱을 찾아보세요.</h1>
      <p className="mt-2 text-sm text-ink/70">
        MEGA 스타트 덱 100 배틀컬렉션 No.001~101. 대표 포켓몬 이름이 없으면 준비 중으로 둡니다.
      </p>

      <form className="mt-5" role="search" onSubmit={(event) => event.preventDefault()}>
        <label htmlFor="deck-query" className="block text-sm font-bold">
          덱 번호 또는 대표 포켓몬
        </label>
        <input
          id="deck-query"
          value={query}
          onChange={(event) => onQuery(event.target.value)}
          inputMode="search"
          placeholder="예: 019"
          className="mt-2 w-full rounded-md border border-line bg-card px-3 py-3 text-base"
        />
      </form>

      <div className="mt-4 flex gap-2 overflow-x-auto pb-1" role="group" aria-label="덱 종류">
        {KINDS.map((item) => (
          <button
            key={item.id}
            type="button"
            aria-pressed={kind === item.id}
            onClick={() => onKind(item.id)}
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
      <div className="mt-3 flex flex-wrap gap-2" role="group" aria-label="포켓몬 타입">
        <button
          type="button"
          aria-pressed={type === ""}
          onClick={() => onType("")}
          className={`min-h-11 rounded-full border px-3 py-2 text-sm ${
            type === "" ? "border-stamp bg-stamp text-white" : "border-line bg-card text-ink"
          }`}
        >
          전체 타입
        </button>
        {types.map((label) => (
          <button
            key={label}
            type="button"
            aria-pressed={type === label}
            onClick={() => onType(label)}
            className={`min-h-11 rounded-full border px-3 py-2 text-sm ${
              type === label ? "border-stamp bg-stamp text-white" : "border-line bg-card text-ink"
            }`}
          >
            {label}
          </button>
        ))}
      </div>
      <label className="mt-3 block text-sm font-bold" htmlFor="key-card">
        주요 카드
      </label>
      <select
        id="key-card"
        value={keyCards.includes(keyCard) ? keyCard : ""}
        onChange={(event) => onKey(event.target.value)}
        className="mt-2 min-h-11 w-full rounded-md border border-line bg-card px-3 py-3 text-base"
      >
        <option value="">전체 주요 카드</option>
        {keyCards.map((name) => (
          <option key={name} value={name}>
            {name}
          </option>
        ))}
      </select>
      <p className="mt-2 text-xs text-ink/60">
        타입과 주요 카드는 확인된 한국어 값만 보여 줍니다. ex와 메가진화는 한국판 이름이 있을 때만
        나눕니다.
      </p>

      <p className="mt-4 text-sm">{shown.length}개</p>
      {shown.length === 0 ? (
        <p className="mt-6 rounded-md border border-line bg-card px-4 py-6 text-sm">
          해당하는 덱이 없습니다. 한국판 카드명이 준비 중이면 번호로 찾아 주세요.
        </p>
      ) : (
        <ul className="mt-3 grid gap-3 sm:grid-cols-2">
          {shown.map((deck) => {
            const image = listImage(deck);
            const names = confirmedNames(deck);
            const name = names.length > 0 ? names.slice(0, 2).join(", ") : "대표 포켓몬 준비 중";
            return (
              <li key={deck.deck_no}>
                <Link
                  to={`/deck/${deck.deck_no}`}
                  className="flex gap-3 rounded-md border border-line bg-card p-3"
                >
                  {image ? (
                    <img
                      src={image}
                      alt=""
                      className="h-24 w-16 shrink-0 rounded-sm object-cover"
                    />
                  ) : (
                    <span className="flex h-24 w-16 shrink-0 items-center justify-center rounded-sm border border-dashed border-line text-center text-xs">
                      준비 중
                    </span>
                  )}
                  <span className="min-w-0">
                    <span className="block font-bold">No.{deck.deck_no}</span>
                    <span className="mt-1 block truncate text-sm">{name}</span>
                    <span className="mt-2 block text-xs text-ink/60">
                      {deck.verification_label} · {deck.total_cards}장
                    </span>
                  </span>
                </Link>
              </li>
            );
          })}
        </ul>
      )}
    </main>
  );
}

export default function DeckListPage() {
  const [params, setParams] = useSearchParams();
  const [query, setQuery] = useState(params.get("q") ?? "");
  const kind = readKind(params.get("kind"));
  const type = params.get("type") ?? "";
  const keyCard = params.get("key") ?? "";

  function writeParams(nextQuery: string, nextKind: DeckKind, nextType: string, nextKey: string) {
    const following = new URLSearchParams(params);
    if (nextQuery) following.set("q", nextQuery);
    else following.delete("q");
    if (nextKind !== "all") following.set("kind", nextKind);
    else following.delete("kind");
    if (nextType) following.set("type", nextType);
    else following.delete("type");
    if (nextKey) following.set("key", nextKey);
    else following.delete("key");
    setParams(following, { replace: true });
  }

  return (
    <DeckList
      decks={decks}
      query={query}
      kind={kind}
      type={type}
      keyCard={keyCard}
      onQuery={(value) => {
        setQuery(value);
        writeParams(value, kind, type, keyCard);
      }}
      onKind={(value) => writeParams(query, value, type, keyCard)}
      onType={(value) => writeParams(query, kind, value, keyCard)}
      onKey={(value) => writeParams(query, kind, type, value)}
    />
  );
}
