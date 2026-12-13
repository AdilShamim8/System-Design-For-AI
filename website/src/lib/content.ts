// Static content loader for the GitHub Pages build.
// All content ships as build-time JSON under /content/*.json; this module is
// the ONE place that knows the basePath and the fetch paths.

export const BASE = "/System-Design-For-AI";
export const GITHUB_REPO = "https://github.com/AdilShamim8/System-Design-For-AI";
export const SITE_URL = "https://adilshamim8.github.io/System-Design-For-AI";

export function contentUrl(name: string): string {
  return `${BASE}/content/${name}.json`;
}

// Client-side cache: one fetch per JSON file per session.
const cache = new Map<string, Promise<unknown>>();

export function loadContent<T>(name: string): Promise<T> {
  if (!cache.has(name)) {
    cache.set(
      name,
      fetch(contentUrl(name))
        .then((r) => {
          if (!r.ok) throw new Error(`content ${name}: HTTP ${r.status}`);
          return r.json() as Promise<T>;
        })
        .catch((e) => {
          cache.delete(name);
          throw e;
        })
    );
  }
  return cache.get(name) as Promise<T>;
}
