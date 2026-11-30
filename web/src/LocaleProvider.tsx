import { createContext, useContext, useState, type ReactNode } from "react";
import { type UiLanguage } from "./locale";

const LocaleContext = createContext<UiLanguage>("ko");
const SetLocaleContext = createContext<(language: UiLanguage) => void>(() => {});

export function LocaleProvider({
  initial = "ko",
  children,
}: {
  initial?: UiLanguage;
  children: ReactNode;
}) {
  const [language, setLanguage] = useState<UiLanguage>(initial);
  return (
    <SetLocaleContext.Provider value={setLanguage}>
      <LocaleContext.Provider value={language}>{children}</LocaleContext.Provider>
    </SetLocaleContext.Provider>
  );
}

export function useUiLanguage(): UiLanguage {
  return useContext(LocaleContext);
}

export function useSetUiLanguage(): (language: UiLanguage) => void {
  return useContext(SetLocaleContext);
}
