import { Route, Routes } from "react-router-dom";
import DeckListPage from "./pages/DeckListPage";
import DeckPage from "./pages/DeckPage";
import SiteFooter from "./SiteFooter";
import SiteHeader from "./SiteHeader";

export default function App() {
  return (
    <div className="min-h-screen">
      <SiteHeader />
      <Routes>
        <Route path="/" element={<DeckListPage />} />
        <Route path="/deck/:deckNo" element={<DeckPage />} />
      </Routes>
      <SiteFooter />
    </div>
  );
}
