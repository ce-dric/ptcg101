const KANA = /[\u3040-\u30ff\uff66-\uff9d]/;
const CJK = /[\u4e00-\u9fff]/;
const HANGUL = /[가-힣]/;
export const PAGES_ORIGIN = "https://ce-dric.github.io";
export const SITE_BASE = "/ptcg101";

export function sitePath(path: string): string {
  const suffix = path.startsWith("/") ? path : `/${path}`;
  return suffix === "/" ? `${SITE_BASE}/` : `${SITE_BASE}${suffix}`;
}

export const SHARE_IMAGE_URL = `${PAGES_ORIGIN}${sitePath("/og/text.png")}`;
const TEXT_ALT = "한국판 카드 이미지는 준비 중입니다";
const KOREAN_IMAGE_HOSTS = ["pokemoncard.co.kr", "pokemonkorea.co.kr"];
const JAPANESE_IMAGE_HOSTS = ["pokemon-card.com", "pokecahack.com"];

export type SeoCard = {
  name_ko: string | null;
};

export type SeoDeck = {
  deck_no: string;
  featured_pokemon: string[];
  summary_ko: string | null;
  image_url: string | null;
  image_status: string | null;
  cards: SeoCard[];
};

export type PageMeta = {
  title: string;
  description: string;
  image: string;
  imageAlt: string;
  jsonLd: Record<string, unknown>;
  robots?: string;
};

export const HOME_TITLE = "스타트덱100 | 포켓몬 카드 게임의 시작";
export const HOME_DESCRIPTION =
  "MEGA 스타트 덱 100 배틀컬렉션 No.001~101. 나의 첫 번째 덱을 찾아보세요. 한국판 카드명과 이미지만 보여 주는 비공식 팬 사이트입니다.";

function koreanText(value: string | null | undefined): string | null {
  if (!value) return null;
  const text = value.trim();
  if (!text || KANA.test(text) || CJK.test(text)) return null;
  return text;
}

export function displayNames(deck: SeoDeck): string[] {
  const seen = new Set<string>();
  const names: string[] = [];
  const pool = [
    ...deck.featured_pokemon,
    ...deck.cards.flatMap((card) => (card.name_ko ? [card.name_ko] : [])),
  ];
  for (const raw of pool) {
    const name = koreanText(raw);
    if (!name || !HANGUL.test(name) || seen.has(name)) continue;
    seen.add(name);
    names.push(name);
  }
  return names;
}

function hostOf(url: string): string | null {
  try {
    return new URL(url).hostname.toLowerCase();
  } catch {
    return null;
  }
}

function matchesHost(host: string, domains: string[]): boolean {
  return domains.some((domain) => host === domain || host.endsWith(`.${domain}`));
}

export function shareImage(deck: SeoDeck): { url: string; alt: string } {
  const fallback = { url: SHARE_IMAGE_URL, alt: TEXT_ALT };
  if (!deck.image_url || deck.image_status === "준비 중") return fallback;
  const host = hostOf(deck.image_url);
  if (!host || matchesHost(host, JAPANESE_IMAGE_HOSTS)) return fallback;
  if (!matchesHost(host, KOREAN_IMAGE_HOSTS)) return fallback;
  const names = displayNames(deck);
  const alt = names.length > 0 ? `${names[0]} 한국판 카드` : `스타트덱100 ${deck.deck_no} 한국판 카드`;
  return { url: deck.image_url, alt };
}

export function homeMeta(): PageMeta {
  return {
    title: HOME_TITLE,
    description: HOME_DESCRIPTION,
    image: SHARE_IMAGE_URL,
    imageAlt: TEXT_ALT,
    jsonLd: {
      "@context": "https://schema.org",
      "@type": "WebSite",
      name: "PTCG101",
      alternateName: "포켓몬 카드 게임의 시작",
      inLanguage: "ko",
      description: HOME_DESCRIPTION,
    },
  };
}

export function deckMeta(deck: SeoDeck): PageMeta {
  const names = displayNames(deck).slice(0, 2);
  const title =
    names.length > 0
      ? `스타트덱100 ${deck.deck_no} ${names.join(", ")} 덱 | PTCG101`
      : `스타트덱100 ${deck.deck_no} | PTCG101`;
  const summary = koreanText(deck.summary_ko);
  const image = shareImage(deck);
  let description =
    `MEGA 스타트 덱 100 No.${deck.deck_no}. 한국판 카드명은 준비 중입니다. ` +
    "비공식 팬 사이트입니다.";
  if (summary) description = summary;
  else if (names.length > 0) {
    description =
      `MEGA 스타트 덱 100 No.${deck.deck_no}. 대표 포켓몬 ${names.join(", ")}. ` +
      `${image.alt}. 비공식 팬 사이트입니다.`;
  }
  const jsonLd: Record<string, unknown> = {
    "@context": "https://schema.org",
    "@type": "CollectionPage",
    name: title,
    inLanguage: "ko",
    description,
  };
  if (names.length > 0) {
    jsonLd.about = names.map((name) => ({ "@type": "Thing", name }));
  }
  return { title, description, image: image.url, imageAlt: image.alt, jsonLd };
}

export function missingDeckMeta(): PageMeta {
  return {
    title: "없는 덱 | 스타트덱100",
    description: "요청한 덱 번호는 이 사이트에 없습니다.",
    image: SHARE_IMAGE_URL,
    imageAlt: TEXT_ALT,
    robots: "noindex",
    jsonLd: {
      "@context": "https://schema.org",
      "@type": "WebPage",
      name: "없는 덱",
      inLanguage: "ko",
    },
  };
}

function escapeHtml(value: string): string {
  return value
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

export function headTags(meta: PageMeta): string {
  const json = JSON.stringify(meta.jsonLd).replaceAll("<", "\\u003c");
  const rows = [
    `<title>${escapeHtml(meta.title)}</title>`,
    `<meta name="description" content="${escapeHtml(meta.description)}" />`,
    `<meta property="og:type" content="website" />`,
    `<meta property="og:locale" content="ko_KR" />`,
    `<meta property="og:title" content="${escapeHtml(meta.title)}" />`,
    `<meta property="og:description" content="${escapeHtml(meta.description)}" />`,
    `<meta property="og:image" content="${escapeHtml(meta.image)}" />`,
    `<meta property="og:image:alt" content="${escapeHtml(meta.imageAlt)}" />`,
    `<meta name="twitter:card" content="summary_large_image" />`,
    `<meta name="twitter:title" content="${escapeHtml(meta.title)}" />`,
    `<meta name="twitter:description" content="${escapeHtml(meta.description)}" />`,
    `<meta name="twitter:image" content="${escapeHtml(meta.image)}" />`,
    `<meta name="twitter:image:alt" content="${escapeHtml(meta.imageAlt)}" />`,
  ];
  if (meta.robots) rows.push(`<meta name="robots" content="${escapeHtml(meta.robots)}" />`);
  rows.push(`<script id="ptcg101-jsonld" type="application/ld+json">${json}</script>`);
  return rows.join("\n");
}

export function applyShell(html: string, meta: PageMeta): string {
  const block = `<!-- ptcg101-seo:start -->\n${headTags(meta)}\n<!-- ptcg101-seo:end -->`;
  const pattern = /<!-- ptcg101-seo:start -->[\s\S]*?<!-- ptcg101-seo:end -->/;
  if (!pattern.test(html)) throw new Error("SEO 표시가 없습니다.");
  return html.replace(pattern, block);
}

export function normalizeOrigin(origin: string | null | undefined): string | null {
  if (!origin) return null;
  const value = origin.trim().replace(/\/+$/, "");
  if (!/^https:\/\/[a-z0-9.-]+$/i.test(value)) return null;
  return value;
}

export function sitemapXml(deckNos: string[], origin: string | null): string {
  const base = normalizeOrigin(origin);
  const lines = [
    `<?xml version="1.0" encoding="UTF-8"?>`,
    `<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">`,
  ];
  if (!base) {
    lines.push("  <!-- 배포 도메인이 정해지지 않아 주소는 비워 둡니다. -->");
  } else {
    for (const path of ["/", ...deckNos.map((deckNo) => `/deck/${deckNo}`)]) {
      lines.push(`  <url><loc>${base}${sitePath(path)}</loc></url>`);
    }
  }
  lines.push("</urlset>");
  return `${lines.join("\n")}\n`;
}

export function robotsTxt(origin: string | null): string {
  const base = normalizeOrigin(origin);
  const lines = ["User-agent: *", "Allow: /", ""];
  if (base) lines.push(`Sitemap: ${base}${sitePath("/sitemap.xml")}`, "");
  else lines.push("# 배포 도메인이 정해지면 Sitemap 절대 주소를 넣습니다.", "");
  return `${lines.join("\n")}`;
}
