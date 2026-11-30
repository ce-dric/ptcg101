import { useMemo } from "react";
import { useSearchParams } from "react-router-dom";
import { diffDecks } from "../compare";
import { decks as sourceDecks } from "../decks";
import DocumentMeta from "../DocumentMeta";
import { homeMeta } from "../seo";
import type { PublicDeck } from "../types";

function readNo(value: string | null): string {
  if (!value) return "";
  const text = value.trim();
  if (/^\d+$/.test(text)) return text.padStart(3, "0");
  return text;
}

export function CompareView({
  decks,
  leftNo,
  rightNo,
  onLeft,
  onRight,
}: {
  decks: PublicDeck[];
  leftNo: string;
  rightNo: string;
  onLeft: (value: string) => void;
  onRight: (value: string) => void;
}) {
  const left = decks.find((deck) => deck.deck_no === leftNo);
  const right = decks.find((deck) => deck.deck_no === rightNo);
  const rows = useMemo(() => (left && right ? diffDecks(left, right) : []), [left, right]);
  const meta = {
    ...homeMeta(),
    title: "덱 비교 | 스타트덱100",
    description: "두 덱의 카드 차이를 한국어 이름과 장수로 봅니다. 비공식 팬 사이트입니다.",
  };

  return (
    <main className="mx-auto w-full min-w-0 max-w-5xl overflow-x-clip px-4 py-6">
      <DocumentMeta meta={meta} />
      <h1 className="text-xl font-bold">두 덱 비교</h1>
      <p className="mt-2 text-sm text-ink/70">
        카드 차이는 한국어 이름과 장수만 보여 줍니다. 이름이 없으면 준비 중입니다.
      </p>
      <div className="mt-5 grid gap-3 sm:grid-cols-2">
        <label className="block text-sm font-bold" htmlFor="compare-left">
          왼쪽 덱
          <select
            id="compare-left"
            value={leftNo}
            onChange={(event) => onLeft(event.target.value)}
            className="mt-2 min-h-11 w-full rounded-md border border-line bg-card px-3 py-3 text-base font-normal"
          >
            <option value="">덱을 고르세요</option>
            {decks.map((deck) => (
              <option key={deck.deck_no} value={deck.deck_no}>
                No.{deck.deck_no}
              </option>
            ))}
          </select>
        </label>
        <label className="block text-sm font-bold" htmlFor="compare-right">
          오른쪽 덱
          <select
            id="compare-right"
            value={rightNo}
            onChange={(event) => onRight(event.target.value)}
            className="mt-2 min-h-11 w-full rounded-md border border-line bg-card px-3 py-3 text-base font-normal"
          >
            <option value="">덱을 고르세요</option>
            {decks.map((deck) => (
              <option key={deck.deck_no} value={deck.deck_no}>
                No.{deck.deck_no}
              </option>
            ))}
          </select>
        </label>
      </div>
      {leftNo && rightNo && (!left || !right) ? (
        <p className="mt-6 text-sm">덱을 찾지 못했습니다.</p>
      ) : null}
      {left && right ? (
        <section className="mt-6">
          <p className="text-sm">
            No.{left.deck_no} <span className="rounded-full border border-line px-2 py-1">{left.verification_label}</span>
            {" · "}
            No.{right.deck_no}{" "}
            <span className="rounded-full border border-line px-2 py-1">{right.verification_label}</span>
          </p>
          {rows.length === 0 ? (
            <p className="mt-4 text-sm">차이가 없습니다.</p>
          ) : (
            <ul className="mt-4 grid gap-2">
              {rows.map((row) => (
                <li key={row.card_id} className="min-w-0 rounded-md border border-line bg-card px-3 py-3 text-sm">
                  <span className="block font-bold">{row.name}</span>
                  <span className="mt-1 block text-ink/70">
                    {row.card_id} · 왼쪽 {row.left}장 · 오른쪽 {row.right}장
                  </span>
                </li>
              ))}
            </ul>
          )}
        </section>
      ) : null}
    </main>
  );
}

export default function ComparePage() {
  const [params, setParams] = useSearchParams();
  const leftNo = readNo(params.get("a"));
  const rightNo = readNo(params.get("b"));

  function write(nextLeft: string, nextRight: string) {
    const following = new URLSearchParams(params);
    if (nextLeft) following.set("a", nextLeft);
    else following.delete("a");
    if (nextRight) following.set("b", nextRight);
    else following.delete("b");
    setParams(following, { replace: true });
  }

  return (
    <CompareView
      decks={sourceDecks}
      leftNo={leftNo}
      rightNo={rightNo}
      onLeft={(value) => write(value, rightNo)}
      onRight={(value) => write(leftNo, value)}
    />
  );
}
