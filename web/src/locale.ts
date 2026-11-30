export const UI_LANGS = ["ko", "en", "ja"] as const;

export type UiLang = (typeof UI_LANGS)[number];

const COPY = {
  ko: {
    language: "언어",
    namesStayKorean: "카드명과 이미지는 언어를 바꿔도 한국판만 보여 줍니다.",
    ko: "한국어",
    en: "English",
    ja: "日本語",
  },
  en: {
    language: "Language",
    namesStayKorean: "Card names and images stay Korean in every language.",
    ko: "한국어",
    en: "English",
    ja: "日本語",
  },
  ja: {
    language: "言語",
    namesStayKorean: "カード名と画像は、言語を変えても韓国版だけです。",
    ko: "한국어",
    en: "English",
    ja: "日本語",
  },
} as const;

export type UiCopy = (typeof COPY)[UiLang];

export function readUiLang(value: string | null | undefined): UiLang {
  if (value === "en" || value === "ja") return value;
  return "ko";
}

export function uiCopy(lang: UiLang): UiCopy {
  return COPY[lang];
}

export function koreanCardName(card: { name_ko?: string | null }): string {
  const name = card.name_ko?.trim() ?? "";
  return name || "준비 중";
}
