export const UI_LANGUAGES = ["ko", "ja"] as const;

export type UiLanguage = (typeof UI_LANGUAGES)[number];

const FOREIGN = /[\u3040-\u30ff\uff66-\uff9d\u4e00-\u9fff]/;

const UI_COPY = {
  ko: {
    fanSite: "비공식 팬 사이트",
    language: "언어",
  },
  ja: {
    fanSite: "非公式ファンサイト",
    language: "言語",
  },
} as const;

export type UiKey = keyof (typeof UI_COPY)["ko"];

export function isUiLanguage(value: string): value is UiLanguage {
  return UI_LANGUAGES.some((language) => language === value);
}

export function uiText(language: UiLanguage, key: UiKey): string {
  return UI_COPY[language][key];
}

export function displayCardName(name: string | null | undefined, language: UiLanguage): string {
  if (!isUiLanguage(language)) return "준비 중";
  const value = name?.trim() ?? "";
  if (!value || FOREIGN.test(value)) return "준비 중";
  return value;
}
