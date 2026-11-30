import { Link } from "react-router-dom";

export default function SiteHeader() {
  return (
    <header className="border-b border-line bg-card">
      <div className="mx-auto flex max-w-5xl flex-col gap-2 px-4 py-4">
        <p className="text-xs tracking-wide text-stamp">비공식 팬 사이트</p>
        <Link to="/" className="text-2xl font-bold leading-tight">
          포켓몬 카드 게임의 시작
        </Link>
        <p className="text-sm text-ink/70">Your First Deck, Your First Battle</p>
      </div>
    </header>
  );
}
