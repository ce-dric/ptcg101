import { Link, useSearchParams } from "react-router-dom";
import { readUiLang, UI_LANGS, uiCopy, type UiLang } from "./locale";

export default function SiteHeader() {
  const [params, setParams] = useSearchParams();
  const lang = readUiLang(params.get("lang"));
  const copy = uiCopy(lang);

  function choose(next: UiLang) {
    const following = new URLSearchParams(params);
    if (next === "ko") following.delete("lang");
    else following.set("lang", next);
    setParams(following, { replace: true });
  }

  return (
    <header className="border-b border-line bg-card">
      <div className="mx-auto flex w-full min-w-0 max-w-5xl flex-col gap-2 px-4 py-4">
        <p className="text-xs tracking-wide text-stamp">비공식 팬 사이트</p>
        <Link to="/" className="text-2xl font-bold leading-tight">
          포켓몬 카드 게임의 시작
        </Link>
        <p className="text-sm text-ink/70">Your First Deck, Your First Battle</p>
        <nav aria-label={copy.language} className="flex min-w-0 flex-wrap gap-2">
          {UI_LANGS.map((id) => (
            <button
              key={id}
              type="button"
              aria-pressed={lang === id}
              onClick={() => choose(id)}
              className={`inline-flex min-h-11 items-center rounded-full border px-3 text-sm ${
                lang === id ? "border-stamp bg-stamp text-white" : "border-line bg-card text-ink"
              }`}
            >
              {copy[id]}
            </button>
          ))}
        </nav>
        <p className="break-words text-sm">{copy.namesStayKorean}</p>
      </div>
    </header>
  );
}
