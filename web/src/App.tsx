import { Route, Routes } from "react-router-dom";
import ComparePage from "./pages/ComparePage";
import CardSearchPage from "./pages/CardSearchPage";
import DeckListPage from "./pages/DeckListPage";
import DeckPage from "./pages/DeckPage";
import GuidePage from "./pages/GuidePage";
import ReportPage from "./pages/ReportPage";
import { LocaleProvider } from "./LocaleProvider";
import SiteFooter from "./SiteFooter";
import SiteHeader from "./SiteHeader";

export default function App() {
  return (
    <LocaleProvider>
      <div className="min-h-screen">
        <SiteHeader />
        <Routes>
          <Route path="/" element={<DeckListPage />} />
          <Route path="/compare" element={<ComparePage />} />
          <Route path="/cards" element={<CardSearchPage />} />
          <Route path="/guide" element={<GuidePage />} />
          <Route path="/report" element={<ReportPage />} />
          <Route path="/deck/:deckNo" element={<DeckPage />} />
        </Routes>
        <SiteFooter />
      </div>
    </LocaleProvider>
  );
}
