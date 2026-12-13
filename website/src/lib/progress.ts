"use client";

// Local learning progress — 100% client-side (localStorage), no accounts.
// Keys live under one prefix so reset/export are one-liners.

import { useEffect, useState, useCallback } from "react";

const PREFIX = "sd4ai:";

function read<T>(key: string, fallback: T): T {
  if (typeof window === "undefined") return fallback;
  try {
    const raw = window.localStorage.getItem(PREFIX + key);
    return raw ? (JSON.parse(raw) as T) : fallback;
  } catch {
    return fallback;
  }
}

function write(key: string, value: unknown) {
  try {
    window.localStorage.setItem(PREFIX + key, JSON.stringify(value));
  } catch {
    // private-mode storage: progress silently not persisted (acceptable)
  }
}

/** Subscribe to a namespaced localStorage key with React state. */
export function useLocalState<T>(key: string, initial: T) {
  const [value, setValue] = useState<T>(initial);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    setValue(read(key, initial));
    setLoaded(true);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);

  const update = useCallback(
    (next: T) => {
      setValue(next);
      write(key, next);
    },
    [key]
  );

  return [value, update, loaded] as const;
}

export type Progress = Record<string, true>; // chapter slugs -> done
export type Bookmarks = string[];

export function useProgress() {
  const [done, setDone, loaded] = useLocalState<Progress>("progress", {});

  const toggle = useCallback(
    (slug: string) => {
      const next = { ...done };
      if (next[slug]) delete next[slug];
      else next[slug] = true;
      setDone(next);
    },
    [done, setDone]
  );

  const isDone = useCallback((slug: string) => !!done[slug], [done]);

  const resetAll = useCallback(() => setDone({}), [setDone]);

  return { done, toggle, isDone, resetAll, loaded };
}

export function useBookmarks() {
  const [marks, setMarks, loaded] = useLocalState<Bookmarks>("bookmarks", []);
  const has = useCallback((slug: string) => marks.includes(slug), [marks]);
  const toggle = useCallback(
    (slug: string) => {
      setMarks(marks.includes(slug) ? marks.filter((m) => m !== slug) : [...marks, slug]);
    },
    [marks, setMarks]
  );
  return { marks, has, toggle, loaded };
}

export function exportProgress(): string {
  const out: Record<string, unknown> = {};
  for (let i = 0; i < window.localStorage.length; i++) {
    const k = window.localStorage.key(i);
    if (k?.startsWith(PREFIX)) out[k.slice(PREFIX.length)] = read(k, null);
  }
  return JSON.stringify(out, null, 2);
}

export function importProgress(json: string): boolean {
  try {
    const data = JSON.parse(json) as Record<string, unknown>;
    for (const [k, v] of Object.entries(data)) write(k, v);
    return true;
  } catch {
    return false;
  }
}

export function resetEverything() {
  const doomed: string[] = [];
  for (let i = 0; i < window.localStorage.length; i++) {
    const k = window.localStorage.key(i);
    if (k?.startsWith(PREFIX)) doomed.push(k);
  }
  doomed.forEach((k) => window.localStorage.removeItem(k));
}
