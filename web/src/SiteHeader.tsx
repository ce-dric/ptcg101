import { Link } from "react-router-dom";
import { useSetUiLanguage, useUiLanguage } from "./LocaleProvider";
import { UI_LANGUAGES, isUiLanguage, uiText } from "./locale";

export default function SiteHeader() {
  const language = useUiLanguage();
  const setLanguage = useSetUiLanguage();
  return (
    <header className="border-b border-line bg-card">
      <div className="mx-auto flex max-w-5xl flex-col gap-2 px-4 py-4">
        <div className="flex items-center justify-between gap-3">
          <p className="text-xs tracking-wide text-stamp">{uiText(language, "fanSite")}</p>
          <label className="text-xs text-ink">
            {uiText(language, "language")}
            <select
              className="ml-2 min-h-11 rounded-md border border-line bg-card px-2 text-sm text-ink"
              value={language}
              aria-label={uiText(language, "language")}
              onChange={(event) => {
                if (isUiLanguage(event.target.value)) setLanguage(event.target.value);
              }}
            >
              {UI_LANGUAGES.map((item) => (
                <option key={item} value={item}>
                  {item === "ko" ? "한국어" : "日本語"}
                </option>
              ))}
            </select>
          </label>
        </div>
        <Link to="/" className="text-2xl font-bold leading-tight">
          포켓몬 카드 게임의 시작
        </Link>
        <p className="text-sm text-ink/70">Your First Deck, Your First Battle</p>
      </div>
    </header>
  );
}
