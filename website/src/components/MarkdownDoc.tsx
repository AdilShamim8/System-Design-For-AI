"use client";

import { useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

/**
 * MermaidBlock — client-side mermaid renderer with theme awareness.
 * Failures degrade to the raw diagram source (readable, honest, debuggable).
 */
export function MermaidBlock({ chart, dark }: { chart: string; dark?: boolean }) {
  const [svg, setSvg] = useState("");
  const [error, setError] = useState("");
  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const mermaid = (await import("mermaid")).default;
        mermaid.initialize({
          startOnLoad: false
          , theme: dark ? "dark" : "neutral",
          securityLevel: "strict",
        });
        const id = `mmd-${Math.random().toString(36).slice(2, 9)}`;
        const { svg } = await mermaid.render(id, chart);
        if (!cancelled) {
          setSvg(svg);
          setError("");
        }
      } catch (e) {
        if (!cancelled) {
          setError(String(e));
          setSvg("");
        }
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [chart, dark]);

  if (error) {
    return (
      <figure className="my-6 rounded-lg border border-amber-300 bg-amber-50 p-4 dark:border-amber-800 dark:bg-amber-950/40">
        <figcaption className="mb-2 text-xs font-semibold uppercase tracking-wide text-amber-700 dark:text-amber-400">
          Diagram (source shown — render issue)
        </figcaption>
        <pre className="overflow-x-auto text-xs text-amber-900 dark:text-amber-200">{chart}</pre>
      </figure>
    );
  }
  if (!svg) {
    return (
      <div className="my-6 flex h-40 items-center justify-center rounded-lg border border-slate-200 bg-slate-50 text-sm text-slate-400 dark:border-slate-800 dark:bg-slate-900">
        Rendering diagram…
      </div>
    );
  }
  return (
    <div
      role="img"
      aria-label="Architecture diagram (Mermaid)"
      className="mermaid-host my-6 overflow-x-auto rounded-lg border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900"
      dangerouslySetInnerHTML={{ __html: svg }}
    />
  );
}

type CodeProps = {
  className?: string;
  children?: React.ReactNode;
};

/**
 * MarkdownDoc — the one renderer for all learning content.
 * Safety: rehype-raw is deliberately NOT used; inline HTML is escaped by
 * react-markdown (untrusted HTML never reaches the DOM).
 * Features: GFM tables, mermaid blocks, heading anchors + active TOC,
 * external links open safely, tables scroll on mobile.
 */
export function MarkdownDoc({
  body,
  toc,
  onTocNavigate,
  dark,
}: {
  body: string;
  toc?: { level: number; title: string; slug: string }[];
  onTocNavigate?: (slug: string) => void;
  dark?: boolean;
}) {
  const [activeSlug, setActiveSlug] = useState<string>("");
  const headingRefs = useRef<Map<string, Element>>(new Map());

  // active-heading tracking for the TOC highlight
  useEffect(() => {
    if (!toc?.length) return;
    const obs = new IntersectionObserver(
      (entries) => {
        for (const e of entries) {
          if (e.isIntersecting) setActiveSlug((e.target as Element).id);
        }
      },
      { rootMargin: "-96px 0px -70% 0px" }
    );
    headingRefs.current.forEach((el) => obs.observe(el));
    return () => obs.disconnect();
  }, [toc]);

  const headings: { level: number; title: string; slug: string }[] =
    toc && toc.length > 0
      ? toc
      : (body.match(/^#{2,3} .+$/gm) ?? []).map((h) => {
          const title = h.replace(/^#+\s/, "");
          return {
            level: h.startsWith("###") ? 3 : 2,
            title,
            slug: title.toLowerCase().replace(/[^\w\s-]/g, "").trim().replace(/\s+/g, "-"),
          };
        });

  const registerHeading = (slug: string) => (el: Element | null) => {
    if (el) headingRefs.current.set(slug, el);
  };

  return (
    <div className="grid gap-10 lg:grid-cols-[1fr_240px]">
      <article className="doc prose prose-slate max-w-none dark:prose-invert prose-headings:font-semibold prose-headings:tracking-tight prose-a:text-sky-600 hover:prose-a:text-sky-500 dark:prose-a:text-sky-400 prose-code:before:content-none prose-code:after:content-none prose-code:rounded prose-code:bg-slate-100 dark:prose-code:bg-slate-800 prose-code:px-1.5 prose-code:py-0.5 prose-code:text-[0.9em] prose-pre:bg-slate-950 prose-pre:text-slate-100">
        <ReactMarkdown
          remarkPlugins={[remarkGfm]}
          components={{
            code({ className, children, ...props }: CodeProps) {
              const text = String(children).replace(/\n$/, "");
              const match = /language-(\w+)/.exec(className || "");
              if (match && match[1] === "mermaid") return <MermaidBlock chart={text} dark={dark} />;
              if (!className || !match) {
                if (text.includes("\n")) {
                  return (
                    <code className="block overflow-x-auto rounded-lg bg-slate-950 p-4 text-sm text-slate-100" {...props}>
                      {children}
                    </code>
                  );
                }
                return <code className="rounded bg-slate-100 px-1.5 py-0.5 text-[0.9em] dark:bg-slate-800" {...props}>{children}</code>;
              }
              return (
                <code className={`${className} block`} {...props}>
                  {children}
                </code>
              );
            },
            a({ href, children, ...props }) {
              const isInternal = href?.startsWith("/") || href?.startsWith("#");
              return (
                <a
                  href={href}
                  {...(isInternal ? {} : { target: "_blank", rel: "noopener noreferrer" })}
                  {...props}
                >
                  {children}
                </a>
              );
            },
            table({ children, ...props }) {
              return (
                <div className="my-6 overflow-x-auto rounded-lg border border-slate-200 dark:border-slate-800">
                  <table className="w-full border-collapse text-sm" {...props}>
                    {children}
                  </table>
                </div>
              );
            },
            h2({ children, ...props }) {
              const text = String(children);
              const slug = text.toLowerCase().replace(/[^\w\s-]/g, "").trim().replace(/\s+/g, "-");
              return (
                <h2 id={slug} ref={registerHeading(slug)} className="scroll-mt-24" {...props}>
                  {children}
                </h2>
              );
            },
            h3({ children, ...props }) {
              const text = String(children);
              const slug = text.toLowerCase().replace(/[^\w\s-]/g, "").trim().replace(/\s+/g, "-");
              return (
                <h3 id={slug} ref={registerHeading(slug)} className="scroll-mt-24" {...props}>
                  {children}
                </h3>
              );
            },
          }}
        >
          {body}
        </ReactMarkdown>
      </article>

      {headings.length > 2 && (
        <nav
          aria-label="On this page"
          className="sticky top-24 hidden max-h-[70vh] self-start overflow-y-auto text-sm lg:block"
        >
          <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
            On this page
          </p>
          <ul className="space-y-1.5 border-l border-slate-200 dark:border-slate-800">
            {headings.map((h, i) => (
              <li key={`${h.slug}-${i}`}>
                <button
                  onClick={() => {
                    onTocNavigate?.(h.slug);
                    document.getElementById(h.slug)?.scrollIntoView({ behavior: "smooth" });
                  }}
                  className={`block w-full text-left transition-colors ${
                    h.level === 3 ? "pl-6" : "pl-3"
                  } ${
                    activeSlug === h.slug
                      ? "border-l-2 -ml-px border-sky-500 font-medium text-sky-600 dark:text-sky-400"
                      : "text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200"
                  }`}
                >
                  {h.title}
                </button>
              </li>
            ))}
          </ul>
        </nav>
      )}
    </div>
  );
}
