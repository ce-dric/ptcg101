import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import DocumentMeta from "../DocumentMeta";
import { clearDraft, readDraft, writeDraft, type Draft } from "../draft";
import { readOwned, writeOwned } from "../owned";
import {
  cardSource,
  cardTitle,
  cardsByCategory,
  countEntries,
  deckLinks,
  displayCardImage,
  featuredLabel,
  recordedQuantity,
  visibleDeckCode,
} from "../deckDetail";
import { useUiLanguage } from "../LocaleProvider";
import { findDeck } from "../decks";
import { ERROR_REPORT_URL, PHOTO_REPORT_URL } from "../notice";
import { deckMeta, missingDeckMeta } from "../seo";
import type { PublicDeck } from "../types";

function initialDraft(deckNo: string): Draft {
  if (typeof window === "undefined") return {};
  return readDraft(window.localStorage, deckNo);
}

export function DeckDetail({ deck }: { deck: PublicDeck }) {
  const language = useUiLanguage();
  const code = visibleDeckCode(deck);
  const [notice, setNotice] = useState("");
  const [draft, setDraft] = useState<Draft>(() => initialDraft(deck.deck_no));
  const [owned, setOwned] = useState<string[]>(() =>
    typeof window === "undefined" ? [] : readOwned(window.localStorage, deck.deck_no),
  );
  const recorded = recordedQuantity(deck);
  const groups = cardsByCategory(deck);

  function updateDraft(cardId: string, raw: string) {
    const quantity = Number(raw);
    if (!Number.isInteger(quantity) || quantity < 0 || quantity > 60) return;
    const next = { ...draft, [cardId]: quantity };
    setDraft(next);
    if (typeof window !== "undefined") writeDraft(window.localStorage, deck.deck_no, next);
  }

  function toggleOwned(cardId: string, checked: boolean) {
    const next = checked ? [...owned, cardId] : owned.filter((item) => item !== cardId);
    setOwned(next);
    if (typeof window !== "undefined") writeOwned(window.localStorage, deck.deck_no, next);
  }

  function resetDraft() {
    setDraft({});
    if (typeof window !== "undefined") clearDraft(window.localStorage, deck.deck_no);
  }

  async function copyCode() {
    if (!code) return;
    try {
      await navigator.clipboard.writeText(code);
      setNotice("복사했습니다.");
    } catch {
      setNotice("복사하지 못했습니다. 코드를 길게 눌러 선택해 주세요.");
    }
  }

  return (
    <main className="mx-auto max-w-5xl px-4 py-6">
      <DocumentMeta meta={deckMeta(deck)} />
      <Link to="/" className="inline-flex min-h-11 items-center text-sm text-stamp">
        목록으로
      </Link>
      <p className="mt-4 text-sm text-ink/70">{deck.series}</p>
      <h1 className="break-words text-3xl font-bold">DECK No.{deck.deck_no}</h1>
      <p className="mt-2 text-sm">{deck.verification_label}</p>
      <h2 className="mt-5 text-sm font-bold">대표 포켓몬</h2>
      <p className="mt-1 break-words">{featuredLabel(deck, language)}</p>
      <p className="mt-3 text-sm text-ink/70">상품 장수 {deck.total_cards}장</p>
      {deck.summary_ko ? <p className="mt-4 break-words text-sm leading-6">{deck.summary_ko}</p> : null}

      <h2 className="mt-6 text-sm font-bold">분류별 장수</h2>
      <ul className="mt-2 grid grid-cols-2 gap-2 text-sm">
        {countEntries(deck.category_counts).map((item) => (
          <li key={item.label} className="min-w-0 rounded-md border border-line bg-card px-3 py-2">
            <span className="block text-xs text-ink/70">{item.label}</span>
            <span className="font-bold">{item.count}장</span>
          </li>
        ))}
      </ul>

      <h2 className="mt-6 text-sm font-bold">카드 {deck.total_cards}장</h2>
      <p className="mt-1 text-sm text-ink/70">기록된 카드 {recorded}장</p>
      <p className="mt-2 text-sm">초안 장수는 이 브라우저에만 저장됩니다. 공식 덱 코드가 아닙니다.</p>
      <p className="mt-1 text-sm">보유 체크도 이 브라우저에만 남고, 서버로 보내지 않습니다.</p>
      <button
        type="button"
        onClick={resetDraft}
        className="mt-2 min-h-11 rounded-md border border-line bg-card px-3 text-sm"
      >
        초안 지우기
      </button>
      {groups.length === 0 ? (
        <p className="mt-3 text-sm">카드 목록은 준비 중입니다.</p>
      ) : (
        groups.map((group) => (
          <section key={group.category} className="mt-4">
            <h3 className="text-sm font-bold">{group.category}</h3>
            <ul className="mt-2 space-y-2">
              {group.cards.map((card) => {
                const image = displayCardImage(card);
                const source = cardSource(card.image_source);
                return (
                  <li
                    key={card.card_id}
                    className="grid grid-cols-[3.5rem_minmax(0,1fr)] gap-3 rounded-md border border-line bg-card p-3"
                  >
                    {image ? (
                      <img
                        src={image.url}
                        alt={image.alt}
                        width={56}
                        height={78}
                        className="h-[4.875rem] w-14 rounded-sm object-cover"
                      />
                    ) : (
                      <span className="flex h-[4.875rem] w-14 items-center justify-center rounded-sm border border-dashed border-line text-center text-xs">
                        준비 중
                      </span>
                    )}
                    <div className="min-w-0">
                      <p className="break-words font-bold">{cardTitle(card, language)}</p>
                      <p className="mt-1 break-all text-sm text-ink/70">
                        {card.collection_no ? card.collection_no : "컬렉션 번호 준비 중"}
                      </p>
                      <label className="mt-2 block text-sm" htmlFor={`draft-${card.card_id}`}>
                        초안 장수
                        <input
                          id={`draft-${card.card_id}`}
                          type="number"
                          min={0}
                          max={60}
                          inputMode="numeric"
                          value={draft[card.card_id] ?? card.quantity}
                          onChange={(event) => updateDraft(card.card_id, event.target.value)}
                          className="mt-1 block min-h-11 w-24 rounded-md border border-line bg-card px-2"
                        />
                      </label>
                      <label className="mt-2 flex min-h-11 items-center gap-2 text-sm" htmlFor={`owned-${card.card_id}`}>
                        <input
                          id={`owned-${card.card_id}`}
                          type="checkbox"
                          checked={owned.includes(card.card_id)}
                          onChange={(event) => toggleOwned(card.card_id, event.target.checked)}
                        />
                        보유
                      </label>
                      {source.kind === "link" ? (
                        <p className="mt-1 break-all text-sm">
                          출처{" "}
                          <a className="inline-flex min-h-11 items-center text-stamp underline" href={source.href}>
                            {source.label}
                          </a>
                        </p>
                      ) : (
                        <p className="mt-1 text-sm text-ink/70">{source.text}</p>
                      )}
                    </div>
                  </li>
                );
              })}
            </ul>
          </section>
        ))
      )}

      <h2 className="mt-6 text-sm font-bold">한국 덱 코드</h2>
      {code ? (
        <div className="mt-2">
          <p className="break-all rounded-md border border-line bg-card px-3 py-3 font-mono text-base">{code}</p>
          <button
            type="button"
            className="mt-2 min-h-11 w-full rounded-md bg-stamp px-3 text-sm font-bold text-white"
            onClick={() => void copyCode()}
          >
            덱 코드 복사
          </button>
          {notice ? (
            <p className="mt-2 text-sm" role="status">
              {notice}
            </p>
          ) : null}
        </div>
      ) : (
        <p className="mt-2 text-sm">{deck.verification_label || "검증 전"}</p>
      )}

      <h2 className="mt-6 text-sm font-bold">공식 정보</h2>
      <p className="mt-2 text-sm text-ink/70">
        일본 공식 덱 정보는 구성과 장수의 출처입니다. 카드 이미지가 아닙니다.
      </p>
      <ul className="mt-2 space-y-1 text-sm">
        {deckLinks(deck).map((link) => (
          <li key={link.href}>
            <a className="inline-flex min-h-11 items-center break-all text-stamp underline" href={link.href}>
              {link.label}
            </a>
          </li>
        ))}
      </ul>
      <p className="mt-4 break-words text-sm text-ink/70">
        카드명, 장수, 덱 코드가 다르면{" "}
        <a className="text-stamp underline" href={ERROR_REPORT_URL}>
          오류 제보
        </a>
        로 알려 주세요. 한국판 실물 사진은{" "}
        <a className="text-stamp underline" href={PHOTO_REPORT_URL}>
          카드 사진 제보
        </a>
        에 적어 주세요. 이 화면에는 사진을 올리는 칸이 없고, 일본판 이미지는 받지 않습니다.
      </p>
    </main>
  );
}

export default function DeckPage() {
  const params = useParams();
  const deck = findDeck(params.deckNo ?? "");
  if (!deck) {
    return (
      <main className="mx-auto max-w-5xl px-4 py-8">
        <DocumentMeta meta={missingDeckMeta()} />
        <h1 className="text-xl font-bold">없는 덱입니다.</h1>
        <Link to="/" className="mt-4 inline-flex min-h-11 items-center text-sm text-stamp">
          목록으로
        </Link>
      </main>
    );
  }
  return <DeckDetail key={deck.deck_no} deck={deck} />;
}
