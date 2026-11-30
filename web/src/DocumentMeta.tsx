import { useEffect } from "react";
import type { PageMeta } from "./seo";

function upsertMeta(attr: "name" | "property", key: string, content: string) {
  const selector = `meta[${attr}="${key}"]`;
  let element = document.head.querySelector(selector);
  if (!element) {
    element = document.createElement("meta");
    element.setAttribute(attr, key);
    document.head.appendChild(element);
  }
  element.setAttribute("content", content);
}

export default function DocumentMeta({ meta }: { meta: PageMeta }) {
  useEffect(() => {
    document.title = meta.title;
    document.documentElement.lang = "ko";
    upsertMeta("name", "description", meta.description);
    upsertMeta("name", "robots", meta.robots ?? "index,follow");
    upsertMeta("property", "og:type", "website");
    upsertMeta("property", "og:locale", "ko_KR");
    upsertMeta("property", "og:title", meta.title);
    upsertMeta("property", "og:description", meta.description);
    upsertMeta("property", "og:image", meta.image);
    upsertMeta("property", "og:image:alt", meta.imageAlt);
    upsertMeta("name", "twitter:card", "summary_large_image");
    upsertMeta("name", "twitter:title", meta.title);
    upsertMeta("name", "twitter:description", meta.description);
    upsertMeta("name", "twitter:image", meta.image);
    upsertMeta("name", "twitter:image:alt", meta.imageAlt);
    let script = document.getElementById("ptcg101-jsonld");
    if (!script) {
      script = document.createElement("script");
      script.id = "ptcg101-jsonld";
      script.setAttribute("type", "application/ld+json");
      document.head.appendChild(script);
    }
    script.textContent = JSON.stringify(meta.jsonLd);
    document.head.querySelector('link[rel="canonical"]')?.remove();
  }, [meta]);
  return null;
}
