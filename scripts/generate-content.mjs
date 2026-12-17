#!/usr/bin/env node
/**
 * scripts/generate-content.mjs — the build-time content pipeline for the
 * GitHub Pages website. One source of truth: the repository's Markdown.
 *
 * Reads: chapters/, labs/, case-studies/, interview-prep/, cheatsheets/,
 *        field-notes/, datasets/, diagrams/, GLOSSARY.md + docs/content-stats.json
 * Writes: website/public/content/*.json (static, committed as build artifacts
 *         are regenerated per build; the files are gitignored outputs).
 *
 * Run from repo root: node scripts/generate-content.mjs
 * (CI runs this before `next build` — see .github/workflows/deploy-pages.yml)
 */
import fs from "node:fs";
import path from "node:path";

// Resolve the repo root regardless of where the script is invoked from:
// walk up from this file's directory until we see chapters/ + website/.
import { fileURLToPath } from "node:url";
let ROOT = path.dirname(fileURLToPath(import.meta.url));
for (let i = 0; i < 3; i++) {
  if (fs.existsSync(path.join(ROOT, "chapters")) && fs.existsSync(path.join(ROOT, "website"))) break;
  ROOT = path.dirname(ROOT);
}
const OUT = path.join(ROOT, "website", "public", "content");
fs.mkdirSync(OUT, { recursive: true });

const read = (p) => fs.readFileSync(path.join(ROOT, p), "utf8");
const write = (name, data) =>
  fs.writeFileSync(path.join(OUT, name), JSON.stringify(data, null, 1));

// ---------- frontmatter (small, schema-light parser mirroring the Python validator) ----------
function parseFrontmatter(text) {
  const m = text.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/);
  if (!m) return { fm: {}, body: text };
  const fm = {};
  for (const line of m[1].split("\n")) {
    if (/^\s/.test(line) || line.startsWith("- ") || !line.trim()) continue;
    const idx = line.indexOf(":");
    if (idx > 0) {
      const k = line.slice(0, idx).trim();
      const v = line.slice(idx + 1).trim();
      fm[k] = v.replace(/^"(.*)"$/, "$1");
    }
  }
  const listMatch = m[1].match(/prerequisites:\s*\[([^\]]*)\]/);
  if (listMatch) {
    fm.prerequisites = listMatch[1].split(",").map((s) => s.trim().replace(/"/g, "")).filter(Boolean);
  }
  return { fm, body: text.slice(m[0].length) };
}

// ---------- TOC extraction (## / ###) ----------
function extractToc(body) {
  const toc = [];
  let inFence = false;
  for (const line of body.split("\n")) {
    if (line.trim().startsWith("```")) inFence = !inFence;
    if (inFence) continue;
    const m = line.match(/^(#{2,3})\s+(.*)$/);
    if (m) {
      const title = m[2].replace(/[*`]/g, "").trim();
      const slug = title.toLowerCase()
        .replace(/[^\w\s-]/g, "").trim().replace(/\s+/g, "-");
      toc.push({ level: m[1].length, title, slug });
    }
  }
  return toc;
}

// ---------- relative-link repair: repo-relative -> site-relative ----------
// GitHub links like ./x.md or ../../y.md inside a doc render differently on
// the site; we keep them as GitHub URLs (canonical) so nothing silently breaks.
function absoluteGitHubUrl(filepath) {
  return `https://github.com/AdilShamim8/System-Design-For-AI/blob/main/${filepath}`;
}

// ---------- chapters ----------
const TRACKS = [
  { dir: "chapters/00-start-here", id: "foundations", label: "Module 0 · Start Here", color: "sky" },
  { dir: "chapters/01-ml-system-design", id: "ml", label: "Track A · Classical ML", color: "emerald" },
  { dir: "chapters/02-genai-system-design", id: "genai", label: "Track B · GenAI / LLM", color: "amber" },
  { dir: "chapters/03-agentic-system-design", id: "agentic", label: "Track C · Agentic AI", color: "rose" },
  { dir: "chapters/04-cross-cutting", id: "cross-cutting", label: "Cross-Cutting", color: "violet" },
  { dir: "chapters/05-design-studio", id: "capstone", label: "Capstone Studio", color: "cyan" },
  { dir: "chapters/06-distributed-systems", id: "distributed", label: "Track D · Distributed Systems", color: "slate" },
];

const chapters = [];
for (const track of TRACKS) {
  const dir = path.join(ROOT, track.dir);
  if (!fs.existsSync(dir)) continue;
  const files = fs.readdirSync(dir).filter((f) => f.endsWith(".md")).sort();
  for (const f of files) {
    const raw = read(`${track.dir}/${f}`);
    const { fm, body } = parseFrontmatter(raw);
    chapters.push({
      chapter_id: fm.chapter_id || "",
      title: fm.title || f.replace(".md", ""),
      topic: fm.topic || "",
      track: fm.track || track.id,
      trackLabel: track.label,
      est_read_minutes: Number(fm.est_read_minutes) || 20,
      prerequisites: fm.prerequisites || [],
      teaching_goal: fm.teaching_goal || "",
      status: fm.status || "stable",
      bloom_stage: (fm.bloom_stage || "").replace(/[\[\]"]/g, "").split(",").map((s) => s.trim()).filter(Boolean),
      slug: `${track.dir.split("/").slice(1).join("/")}/${f.replace(/\.md$/, "")}`,
      file: `${track.dir}/${f}`,
      github: absoluteGitHubUrl(`${track.dir}/${f}`),
      toc: extractToc(body),
      body,
      wordCount: body.split(/\s+/).length,
    });
  }
}

// ---------- labs ----------
const LAB_GROUPS = [
  { dir: "labs/track-a", prefix: "a" }, { dir: "labs/track-b", prefix: "b" },
  { dir: "labs/track-c", prefix: "c" }, { dir: "labs/cross-cutting", prefix: "x" },
  { dir: "labs/capstones", prefix: "cap" },
];
const labs = [];
for (const g of LAB_GROUPS) {
  const dir = path.join(ROOT, g.dir);
  if (!fs.existsSync(dir)) continue;
  for (const d of fs.readdirSync(dir).sort()) {
    if (!d.startsWith("lab-") && !d.startsWith("cap")) continue;
    const labDir = path.join(dir, d);
    if (!fs.statSync(labDir).isDirectory()) continue;
    const files = {};
    for (const part of ["README", "DATA", "SOLUTION"]) {
      const p = path.join(labDir, `${part}.md`);
      if (fs.existsSync(p)) files[part] = fs.readFileSync(p, "utf8");
    }
    if (!files.README) continue;
    const { fm, body } = parseFrontmatter(files.README);
    // pull the summary table (Prerequisites / Dataset / You will build / Est. time)
    const meta = {};
    for (const line of files.README.split("\n")) {
      const m = line.match(/\*\*(Prerequisites|Dataset|You will build|Est\. time|Hardware)\*\*\s*\|\s*(.*)/);
      if (m) meta[m[1]] = m[2].trim();
    }
    labs.push({
      slug: `${g.dir.split("/").pop()}/${d}`,
      id: d,
      group: g.dir.split("/").pop(),
      github: absoluteGitHubUrl(`${g.dir}/${d}/README.md`),
      hasSolution: !!files.SOLUTION,
      hasData: !!files.DATA,
      ...meta,
      body,
      solution: files.SOLUTION || "",
      data: files.DATA || "",
      toc: extractToc(body),
    });
  }
}

// ---------- case studies ----------
const caseStudies = [];
{
  const dir = path.join(ROOT, "case-studies");
  if (fs.existsSync(dir)) {
    for (const f of fs.readdirSync(dir).filter((x) => x.endsWith(".md") && x !== "README.md").sort()) {
      const body = read(`case-studies/${f}`);
      caseStudies.push({
        slug: f.replace(/\.md$/, ""),
        title: (body.match(/^# (.*)$/m) || [, f])[1],
        subtitle: (body.match(/^\*(.*)\*$/m) || [, ""])[1],
        github: absoluteGitHubUrl(`case-studies/${f}`),
        toc: extractToc(body),
        body,
      });
    }
  }
}

// ---------- interview-prep surfaces ----------
// banks: every ## Q- question extracted with its answer for hidden-solution UI
const banks = [];
{
  const dir = path.join(ROOT, "interview-prep");
  for (const f of fs.readdirSync(dir).filter((x) => x.match(/^0[2-6]-.*questions.*\.md$/)).sort()) {
    const raw = read(`interview-prep/${f}`);
    const { body } = parseFrontmatter(raw);
    const questions = [];
    const parts = body.split(/^## (Q-[^\n]+)$/m);
    const intro = parts[0].trim();
    for (let i = 1; i < parts.length; i += 2) {
      questions.push({ id: parts[i].trim(), answer: (parts[i + 1] || "").trim() });
    }
    banks.push({ file: f, github: absoluteGitHubUrl(`interview-prep/${f}`), intro, questions, count: questions.length });
  }
}

// coding problems
const coding = [];
{
  const dir = path.join(ROOT, "interview-prep/coding");
  if (fs.existsSync(dir)) {
    for (const d of fs.readdirSync(dir).sort()) {
      const p = path.join(dir, d);
      if (!fs.statSync(p).isDirectory()) continue;
      const rp = path.join(p, "README.md");
      if (!fs.existsSync(rp)) continue;
      const raw = fs.readFileSync(rp, "utf8");
      const title = (raw.match(/^# (.*)$/m) || [, d])[1];
      coding.push({ slug: d, title, github: absoluteGitHubUrl(`interview-prep/coding/${d}/README.md`), body: raw });
    }
  }
}

// mock interviews
const mocks = [];
{
  const dir = path.join(ROOT, "interview-prep/mock-interviews");
  if (fs.existsSync(dir)) {
    for (const f of fs.readdirSync(dir).filter((x) => x.endsWith(".md") && x !== "README.md").sort()) {
      const raw = fs.readFileSync(path.join(dir, f), "utf8");
      mocks.push({
        slug: f.replace(/\.md$/, ""),
        title: (raw.match(/^# (.*)$/m) || [, f])[1],
        github: absoluteGitHubUrl(`interview-prep/mock-interviews/${f}`),
        body: raw,
        toc: extractToc(raw),
      });
    }
  }
}

// flashcard decks (cards are "**front**\n\n> back" pairs)
const decks = [];
{
  const dir = path.join(ROOT, "interview-prep/flashcards");
  for (const f of fs.readdirSync(dir).filter((x) => x.endsWith(".md") && x !== "README.md").sort()) {
    const raw = fs.readFileSync(path.join(dir, f), "utf8");
    const cards = [];
    const parts = raw.split(/\n\n(?=\*\*)/);
    for (const p of parts) {
      const m = p.match(/^\*\*(.+?)\*\*\s*\n\n?>\s*([\s\S]+)$/);
      if (m) cards.push({ front: m[1].trim(), back: m[2].trim() });
    }
    decks.push({
      slug: f.replace(/\.md$/, ""),
      title: (raw.match(/^# (.*)$/m) || [, f.replace(".md", "")])[1],
      github: absoluteGitHubUrl(`interview-prep/flashcards/${f}`),
      cardCount: cards.length,
      cards,
    });
  }
}

// one-pagers
const onePagers = [];
{
  const dir = path.join(ROOT, "interview-prep/one-pagers");
  if (fs.existsSync(dir)) {
    for (const f of fs.readdirSync(dir).filter((x) => x.endsWith(".md") && x !== "README.md").sort()) {
      const raw = fs.readFileSync(path.join(dir, f), "utf8");
      onePagers.push({
        slug: f.replace(/\.md$/, ""),
        title: (raw.match(/^# (.*)$/m) || [, f])[1],
        github: absoluteGitHubUrl(`interview-prep/one-pagers/${f}`),
        body: raw, toc: extractToc(raw),
      });
    }
  }
}

// cheatsheets, field notes, datasets, diagrams
const simple = (dir, out) => {
  const items = [];
  if (fs.existsSync(path.join(ROOT, dir))) {
    for (const f of fs.readdirSync(path.join(ROOT, dir)).filter((x) => x.endsWith(".md") && x !== "README.md").sort()) {
      const raw = read(`${dir}/${f}`);
      items.push({
        slug: f.replace(/\.md$/, ""),
        title: (raw.match(/^# (.*)$/m) || [, f.replace(".md", "")])[1],
        github: absoluteGitHubUrl(`${dir}/${f}`),
        body: raw, toc: extractToc(raw),
      });
    }
  }
  return items;
};
const cheatsheets = simple("cheatsheets");
const fieldNotes = simple("field-notes");
const datasets = simple("datasets");
const diagramNotes = simple("diagrams");
const readingLibrary = simple("docs/learn");

// glossary terms
const glossary = [];
{
  const raw = read("GLOSSARY.md");
  for (const m of raw.matchAll(/\*\*(.+?)\*\* — (.+)$/gm)) {
    glossary.push({ term: m[1], definition: m[2] });
  }
}

// ---------- stats (single source of truth) ----------
const stats = JSON.parse(read("docs/content-stats.json"));

// ---------- search index (flat, small: titles + key terms) ----------
const searchIndex = [];
const push = (type, title, path, extra = "") =>
  searchIndex.push({ type, title, path, extra: extra.toLowerCase().slice(0, 300) });
for (const c of chapters) push("chapter", c.title, c.slug, `${c.topic} ${c.teaching_goal}`);
for (const l of labs) push("lab", `${l.id} — ${String(l["You will build"] ?? "").slice(0, 60)}`, l.slug, `${l["You will build"] || ""} ${l.Dataset || ""}`);
for (const s of caseStudies) push("case-study", s.title, s.slug, s.subtitle);
for (const b of banks) b.questions.forEach((q) => push("question", q.id, `interview-prep/${b.file}`, ""));
for (const d of decks) push("deck", d.title, `flashcards/${d.slug}`, `${d.cardCount} cards`);
for (const c of coding) push("coding", c.title, `coding/${c.slug}`, "");
for (const m of mocks) push("mock", m.title, `mocks/${m.slug}`, "");
for (const c of cheatsheets) push("cheatsheet", c.title, `cheatsheets/${c.slug}`, "");
for (const f of fieldNotes) push("field-note", f.title, `field-notes/${f.slug}`, "");
for (const o of onePagers) push("one-pager", o.title, `one-pagers/${o.slug}`, "");
for (const g of glossary) push("glossary", g.term, `glossary`, g.definition);

// ---------- write everything ----------
write("chapters.json", chapters);
write("chapters-index.json", chapters.map(({ body, toc, ...rest }) => rest));
write("labs.json", labs);
write("case-studies.json", caseStudies);
write("banks.json", banks);
write("coding.json", coding);
write("mocks.json", mocks);
write("decks.json", decks);
write("one-pagers.json", onePagers);
write("cheatsheets.json", cheatsheets);
write("field-notes.json", fieldNotes);
write("datasets.json", datasets);
write("reading-library.json", readingLibrary);
write("diagrams.json", diagramNotes);
write("glossary.json", glossary);
write("stats.json", stats);
write("search.json", searchIndex);
write("tracks.json", TRACKS);

const total = {
  chapters: chapters.length, labs: labs.length, caseStudies: caseStudies.length,
  banks: banks.reduce((n, b) => n + b.count, 0), mocks: mocks.length, coding: coding.length,
  decks: decks.length, cards: decks.reduce((n, d) => n + d.cardCount, 0),
  cheatsheets: cheatsheets.length, fieldNotes: fieldNotes.length, glossary: glossary.length,
  onePagers: onePagers.length, datasets: datasets.length, searchEntries: searchIndex.length,
};

// ---------- sitemap.xml + robots.txt (static export has no runtime) ----------
{
  const SITE = "https://adilshamim8.github.io/System-Design-For-AI";
  const urls = [
    `${SITE}/`,
    `${SITE}/learn`, `${SITE}/roadmap`, `${SITE}/labs`, `${SITE}/case-studies`,
    `${SITE}/interview`, `${SITE}/interview/banks`, `${SITE}/interview/coding`,
    `${SITE}/interview/mocks`, `${SITE}/interview/flashcards`, `${SITE}/interview/one-pagers`,
    `${SITE}/cheatsheets`, `${SITE}/field-notes`, `${SITE}/datasets`, `${SITE}/glossary`,
    `${SITE}/playground`, `${SITE}/reading-library`,
  ];
  for (const c of chapters) urls.push(`${SITE}/learn/${c.slug}`);
  for (const s of caseStudies) urls.push(`${SITE}/case-studies/${s.slug}`);
  const today = new Date().toISOString().slice(0, 10);
  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls.map((u) => `  <url><loc>${u}</loc><lastmod>${today}</lastmod></url>`).join("\n")}
</urlset>
`;
  fs.writeFileSync(path.join(ROOT, "website", "public", "sitemap.xml"), xml);
  fs.writeFileSync(
    path.join(ROOT, "website", "public", "robots.txt"),
    `User-agent: *\nAllow: /\nSitemap: ${SITE}/sitemap.xml\n`
  );
  console.log("sitemap:", urls.length, "urls");
}

console.log("content generated:", JSON.stringify(total));
