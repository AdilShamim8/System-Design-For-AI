#!/usr/bin/env python3
"""scripts/validate_content.py — the content validator for CI and local use.

Checks, in order:
  1. Chapter frontmatter schema: required fields, unique chapter_id, enum checks
     (track, status), prerequisites resolve to existing chapter_ids, no cycles.
  2. primary_diagram paths (when present) exist on disk.
  3. Markdown hygiene: unclosed code fences, broken relative links.
  4. Count consistency: scenario questions, mocks, coding problems, decks/cards,
     cheatsheets, drills, one-pagers — computed from files, compared against
     docs/content-stats.json (the single source of truth) when present.
  5. Optional --write-stats mode regenerates docs/content-stats.json.

Exit code 0 = all green; non-zero = failures listed on stdout.
Usage:
  python3 scripts/validate_content.py
  python3 scripts/validate_content.py --write-stats
"""
import os, re, sys, json, glob, argparse

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

REQUIRED = ["chapter_id", "title", "topic", "track", "bloom_stage",
            "est_read_minutes", "prerequisites", "teaching_goal", "status", "last_updated"]
TRACKS = {"foundations", "ml", "genai", "agentic", "cross-cutting", "studio", "capstone", "distributed"}
STATUS = {"draft", "stable", "retired"}
failures = []
notes = []


def parse_frontmatter(text):
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?", text, re.S)
    if not m:
        return None
    fm, out = {}, text[m.end():]
    for line in m.group(1).split("\n"):
        if re.match(r"^\s", line) or line.startswith("- ") or not line.strip():
            continue  # scalar-only parser; lists kept raw below
        if ":" in line:
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"')
    # prerequisites as a raw list
    pm = re.search(r"prerequisites:\s*\[(.*?)\]", m.group(1))
    if pm:
        fm["_prereqs_raw"] = [x.strip().strip('"') for x in pm.group(1).split(",") if x.strip()]
    return fm


def main(write_stats=False):
    # ---------- 1. chapters ----------
    chapters = {}
    for f in sorted(glob.glob("chapters/*/[!R]*.md")):
        fm = parse_frontmatter(open(f, encoding="utf-8").read())
        if fm is None:
            failures.append(f"{f}: missing frontmatter")
            continue
        for field in REQUIRED:
            if field not in fm:
                failures.append(f"{f}: missing required field '{field}'")
        if fm.get("track") and fm["track"] not in TRACKS:
            failures.append(f"{f}: illegal track '{fm['track']}'")
        if fm.get("status") and fm["status"] not in STATUS:
            failures.append(f"{f}: illegal status '{fm['status']}'")
        cid = fm.get("chapter_id")
        if cid:
            if cid in chapters:
                failures.append(f"{f}: duplicate chapter_id '{cid}' (also {chapters[cid]})")
            chapters[cid] = f
        # 2. diagram path check
        pd = fm.get("primary_diagram")
        if pd:
            if not os.path.exists(pd.rstrip("/")):
                failures.append(f"{f}: primary_diagram path does not exist: '{pd}'")
        else:
            notes.append(f"{f}: no primary_diagram (optional field)")
    # prerequisite resolution + cycle detection
    for cid, f in chapters.items():
        fm = parse_frontmatter(open(f, encoding="utf-8").read())
        for pre in fm.get("_prereqs_raw", []):
            if pre not in chapters:
                failures.append(f"{f}: prerequisite '{pre}' does not resolve to any chapter_id")
    seen, stack = set(), []
    def visit(cid):
        if cid in stack:
            failures.append(f"prereq cycle: {' -> '.join(stack + [cid])}")
            return
        if cid in seen:
            return
        stack.append(cid); seen.add(cid)
        fm = parse_frontmatter(open(chapters[cid], encoding="utf-8").read())
        for pre in fm.get("_prereqs_raw", []):
            if pre in chapters:
                visit(pre)
        stack.pop()
    for cid in chapters:
        visit(cid)

    # ---------- 3. markdown hygiene ----------
    md_files = [p for p in glob.glob("**/*.md", recursive=True)
                if not any(x in p for x in (".github/", "node_modules/", "website/", "docs/audit/audit_data.json"))]
    for p in md_files:
        t = open(p, encoding="utf-8", errors="ignore").read()
        if len(re.findall(r"^```", t, re.M)) % 2:
            failures.append(f"{p}: unclosed code fence")
        for m in re.finditer(r"\]\((\.\.?/[^)#\s]+?)(#[^)]*)?\)", t):
            target = os.path.normpath(os.path.join(os.path.dirname(p), m.group(1)))
            if not os.path.exists(target):
                failures.append(f"{p}: broken relative link -> {m.group(1)}")

    # ---------- 4. counts vs content-stats.json ----------
    def bank_q(f):
        return len(re.findall(r"^## Q-", open(f, encoding="utf-8", errors="ignore").read(), re.M))
    stats = {
        "generated": "by scripts/validate_content.py",
        "bank_questions": sum(bank_q(f) for f in glob.glob("interview-prep/0[2-6]-*questions*.md")),
        "mocks": len(glob.glob("interview-prep/mock-interviews/mock-*.md")),
        "coding_problems": len(glob.glob("interview-prep/coding/coding-*/")),
        "flashcard_decks": len([f for f in glob.glob("interview-prep/flashcards/*.md") if "README" not in f]),
        "flashcard_cards": sum(len(re.findall(r"^> ", open(f, encoding="utf-8", errors="ignore").read(), re.M))
                                for f in glob.glob("interview-prep/flashcards/*.md") if "README" not in f),
        "cheatsheets": len(glob.glob("cheatsheets/[0-9]*.md")),
        "chapters": len(glob.glob("chapters/*/[!R]*.md")),
        "labs": len(glob.glob("labs/*/*/README.md")) - len(glob.glob("labs/code/*/README.md")),
        "capstones": len(glob.glob("labs/capstones/cap*/README.md")),
        "one_pagers": len(glob.glob("interview-prep/one-pagers/[0-9]*.md")),
        "dataset_cards": len(glob.glob("datasets/*.md")),
        "field_notes": len(glob.glob("field-notes/*.md")),
        "diagram_notes": len(glob.glob("diagrams/[0-9]*.md")),
    }
    stats_file = "docs/content-stats.json"
    if write_stats:
        json.dump(stats, open(stats_file, "w"), indent=1)
        print(f"wrote {stats_file}")
    elif os.path.exists(stats_file):
        claimed = json.load(open(stats_file))
        for k, v in stats.items():
            if k == "generated":
                continue
            if claimed.get(k) != v:
                failures.append(f"content-stats.json: '{k}' claims {claimed.get(k)}, files say {v} (run validate_content.py --write-stats)")
    else:
        notes.append("docs/content-stats.json absent — run with --write-stats to create the source of truth")

    # ---------- report ----------
    print(f"chapters: {len(chapters)} | md files checked: {len(md_files)}")
    for n in notes[:5]:
        print("note:", n)
    if failures:
        print(f"\nFAILURES ({len(failures)}):")
        for f_ in failures:
            print(" -", f_)
        return 1
    print("\nALL CONTENT CHECKS GREEN")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--write-stats", action="store_true")
    sys.exit(main(ap.parse_args().write_stats))
