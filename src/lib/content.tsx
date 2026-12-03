// Author: UKARAKAS | Date: 09.11.2026 | Loads site content from the server once and shares it with all pages
import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { defaultContent, mergeWithDefaults, type SiteContent } from "./defaultContent";

interface ContentContextValue {
  content: SiteContent;
  setContent: (c: SiteContent) => void;
}

const ContentContext = createContext<ContentContextValue>({ content: defaultContent, setContent: () => {} });

// Wait at most this long for the server before showing the default content
const MAX_WAIT_MS = 1500;

export const ContentProvider = ({ children }: { children: ReactNode }) => {
  const [content, setContent] = useState<SiteContent>(defaultContent);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    const timer = window.setTimeout(() => setReady(true), MAX_WAIT_MS);
    fetch("/api/content.php", { cache: "no-store" })
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => {
        if (data && data.content) setContent(mergeWithDefaults(data.content));
      })
      .catch(() => {
        // No PHP (local dev) or network error: keep the defaults
      })
      .finally(() => {
        window.clearTimeout(timer);
        setReady(true);
      });
    return () => window.clearTimeout(timer);
  }, []);

  // A short blank screen avoids flashing old default texts before saved content arrives
  if (!ready) return null;

  return <ContentContext.Provider value={{ content, setContent }}>{children}</ContentContext.Provider>;
};

export const useContent = (): SiteContent => useContext(ContentContext).content;
export const useSetContent = () => useContext(ContentContext).setContent;

const SITE_URL = "https://www.aktasmakinagrup.com";

/** Creates or updates a <link>/<meta> tag in <head>. */
const setHeadTag = (selector: string, create: () => HTMLElement, attr: string, value: string) => {
  let el = document.head.querySelector<HTMLElement>(selector);
  if (!el) {
    el = create();
    document.head.appendChild(el);
  }
  el.setAttribute(attr, value);
};

/** Removes a tag from <head> if it exists. */
const removeHeadTag = (selector: string) => document.head.querySelector(selector)?.remove();

/** Sets the browser tab title for a page. */
// UKARAKAS 03.12.2026 - also sets the page's own canonical URL and og:url. A single canonical
// pointing at the home page made Google treat every other page as a duplicate (Search Console:
// "Alternate page with proper canonical tag"). With noIndex the page asks search engines to skip it.
export const usePageTitle = (title?: string, options: { noIndex?: boolean } = {}) => {
  const { noIndex = false } = options;
  useEffect(() => {
    document.title = title
      ? `${title} | Aktaş Grup Makina & Klima`
      : "Aktaş Grup - Endüstriyel Makine ve Klima Bakım, Onarım & Satış";

    // "/contact/" and "/contact" are the same page: use one form without the trailing slash
    const path = window.location.pathname.replace(/\/+$/, "") || "/";
    const url = SITE_URL + path;
    setHeadTag('link[rel="canonical"]', () => Object.assign(document.createElement("link"), { rel: "canonical" }), "href", url);
    setHeadTag('meta[property="og:url"]', () => {
      const m = document.createElement("meta");
      m.setAttribute("property", "og:url");
      return m;
    }, "content", url);

    if (noIndex) {
      setHeadTag('meta[name="robots"]', () => Object.assign(document.createElement("meta"), { name: "robots" }), "content", "noindex");
    } else {
      removeHeadTag('meta[name="robots"]');
    }
  }, [title, noIndex]);
};
