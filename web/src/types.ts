export type CategoryCounts = {
  포켓몬: number;
  트레이너스: number;
  에너지: number;
  미분류: number;
};

export type PublicCard = {
  card_id: string;
  collection_no: string | null;
  name_ko: string | null;
  name_status: string | null;
  category: string;
  quantity: number;
  image_url: string | null;
  image_status: string | null;
  image_source: string | null;
  image_permission: string;
};

export type PublicDeck = {
  deck_no: string;
  series: string;
  featured_pokemon: string[];
  total_cards: number;
  kr_deck_code: string | null;
  jp_source: string | null;
  verification_status: string;
  verification_label: string;
  category_counts: CategoryCounts;
  cards: PublicCard[];
  summary_ko: string | null;
  image_url: string | null;
  image_status: string;
  types_ko?: string[];
  key_cards_ko?: string[];
};

export type DeckKind = "all" | "ex" | "mega";
