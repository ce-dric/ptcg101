import { Route, Routes } from "react-router-dom";
import ComparePage from "./pages/ComparePage";
import CardSearchPage from "./pages/CardSearchPage";
import DeckListPage from "./pages/DeckListPage";
import GuidePage from "./pages/GuidePage";
import DeckPage from "./pages/DeckPage";
import ReportPage from "./pages/ReportPage";
import SiteFooter from "./SiteFooter";
import SiteHeader from "./SiteHeader";

export default function App() {
  return (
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
  );
}
