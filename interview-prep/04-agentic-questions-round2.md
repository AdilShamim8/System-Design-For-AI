# Agentic System Design Questions — Round 2

**Five more, all operations.** Round 1 covered the loop and the tools; round 2 covers what happens when agents run for real — at 3 AM, in front of auditors, and across a fleet you can't watch. These are staff-level probes: the design is assumed; the question is whether you can *run* it.

## Q-AG-10 — The Fleet at 3 AM

**Scenario:** Your company runs 4,000 conversational agents in production. At 02:14, an upstream prompt-template service starts returning templates with an unrendered placeholder. Agents are producing malformed replies to every user. Nobody is awake.

**Your task:** Design the 3 AM story before it happens.

### Worked answer

The oncall's experience is the design artifact. Detection (before humans notice): output-schema validation on every generation (b7's layer) fires within seconds — malformed output rate crosses its SLO and pages; the runbook's first line is the mitigation, not the diagnosis. Mitigation (minutes): the gateway applies the last-known-good template from its local cache — versioned templates mean rollback is config, not code (this is why template/version pinning is an agent-platform requirement, not a nicety). Blast-radius control: per-tenant circuit breakers (cap2's isolation) stop one upstream's failure from becoming every agent's failure; the fleet degrades to template-less canned responses rather than garbage. Diagnosis (morning): the trace on the first failed generation (c5: traces are the product) shows the unrendered placeholder — root cause is a 20-line diff in the template service, found before the postmortem meeting starts. The staff-level point: every element here — schema validation, versioned rollback, circuit breakers, trace-first debugging — was an architecture decision made months before the incident. 3 AM is when architecture pays its bill.

**Grounding:** Chapters C.1, X.5 · Labs b7, c5 · cheatsheet #10 · diagrams/5

---

## Q-AG-11 — The Auditor Wants the Tapes

**Scenario:** An enterprise customer's auditors demand 18 months of agent decision logs: every tool call, every input, every output, who approved what, and provable integrity. Your logs currently live in a 30-day observability backend.

**Your task:** Design for auditability without drowning in storage.

### Worked answer

The core move: separate *observability* from *audit* — they look like the same data but have opposite economics (observability is hot, sampled, expensive-per-GB, 30-day; audit is cold, complete, write-once, 18-month). Audit stream: every decision-relevant event (tool call, approval, generation, human override) lands in an append-only log (S3-class object storage with object lock / WORM), partitioned by tenant and month — storage at ~$23/TB/month for cold tiers means 18 months of even a heavy fleet is a rounding error next to your LLM bill. Completeness is the hard part: define the event schema *before* the first audit (c5's trace schema is the starting point — tool name, hashed inputs, output hash, approver, policy version), because you cannot backfill what you didn't capture. Integrity: hash-chain events per tenant-day (each record includes the previous record's hash — tampering is provable, not assumed) and anchor the chain head periodically. Access: audit logs are read-on-demand, not searchable — build the export path (auditor gets signed manifests + a manifest-verifier script), not a query interface. The trap in the question: retrofitting audit onto an observability tool — you'll pay hot-storage prices for cold data and still fail the completeness check.

**Grounding:** Chapters C.2, C.5, X.3 · cheatsheet #10 · ai-stack/observability-eval.md

---

## Q-AG-12 — Agent or Workflow?

**Scenario:** A stakeholder wants 'an agent' for invoice processing: 3 document types, 5 extraction fields, a validation rule set, and a $500 approval threshold. Volumes are 2,000/day. You suspect a workflow engine would be better.

**Your task:** Make the case — either way — with a decision framework.

### Worked answer

The framework: agentification pays when the *path* is unpredictable and the *failure cost* is bounded; workflow pays when the path is enumerable and the failure cost is high. Invoice processing: the path IS enumerable (parse → extract → validate → route by amount → approve) — the variance is in the *extraction*, not the routing. So: deterministic workflow spine + LLM at the two genuinely fuzzy steps (extraction, and maybe a classification edge case) — this is the C.1 lesson inverted: agents earn their complexity budget only where variability lives. The math that wins the room: an LLM call at each of 5 steps for 2,000 invoices/day at ~2K tokens/call ≈ $180–600/month at mid-tier pricing *per step* — a workflow with LLM at 2 steps cuts that 60% and removes 3 non-determinism surfaces from an audit-relevant process. Where the stakeholder is right: if invoices arrive in 40 formats across 12 languages with routing rules that change quarterly, the path stops being enumerable — then an agent with a tool grid (c2) plus human gates at the $500 line is justified. The decision test to say out loud: 'we agentify the steps where we cannot enumerate the cases; we workflow everything else.' That sentence is the whole answer.

**Grounding:** Chapters C.1, C.2, B.6 · Lab c1 · cheatsheet #3

---

## Q-AG-13 — The Sandbox That Leaked

**Scenario:** Your coding agent runs user-submitted code in a sandbox. Security review finds: the sandbox shares a host with other tenants, has network access, and keeps a 30-day credential on disk. The agent is 30% slower in a stricter sandbox.

**Your task:** Design the sandbox tier list — and defend the 30%.

### Worked answer

Tier by blast radius, not by user. Tier 0 (trusted, signed, org-internal code): shared host, warm pool — speed matters, code is accountable. Tier 1 (untrusted, user-submitted, no credentials): ephemeral VM or gVisor-class isolation, no network egress by default (allow-listed package registries only), no persistent disk — 30% slower, non-negotiable (my c4 lab ran exactly this trade: strict isolation cost ~30% latency; the alternative is a tenant escaping into another tenant's run). Tier 2 (untrusted + needs network, e.g. 'test against my staging API'): network policy per-destination with per-run credentials minted and destroyed at run end — nothing 30-day on disk, ever; the credential lifetime equals the run lifetime. The defense of the 30%: frame it as the price of the worst day — 'the 30% applies to untrusted code only, and the counterfactual is cross-tenant data exposure, which is an incident report and a contract breach, not a latency number.' Where you can win the 30% back: warm pools of pre-booted Tier-1 sandboxes (amortize the boot, keep the isolation), snapshot-restore instead of cold start, and running the *model* call outside the sandbox (the agent decides outside; only the execution is jailed). The architecture sentence: the agent's intelligence is expensive and shared; its *hands* are cheap and disposable — isolate the hands.

**Grounding:** Chapter C.5, C.6 · Lab c4 · cheatsheet #10 · ai-stack/serving-infra.md

---

## Q-AG-14 — The Agent That Got Promoted

**Scenario:** Your support agent works so well the business wants to expand it: refund approvals up to $200, subscription changes, and account deletion. Each new capability was 'just one more tool.' Nobody has re-looked at the design in six months.

**Your task:** Audit the agent's capability surface — what's the checklist?

### Worked answer

The audit has five gates; anything failing a gate gets demoted until fixed. (1) Capability inventory: list every tool with its blast radius (read, write-money, write-identity, irreversible) — the exercise usually finds tools nobody remembers adding; cap the inventory at what the *current* eval set covers (an unevaluated tool is an unmonitored tool). (2) Authority alignment: irreversible actions need human gates regardless of accuracy (c2's grid) — account deletion has no rollback, so it never gets full autonomy; $200 refunds sit at the edge: acceptable with per-customer daily caps and a sampled human audit. (3) Injection surface: each new tool multiplies the attack surface (indirect injection via a 'refund my order' note inside a support email — my c3 numbers: unguarded compliance 30–60%, the filter+hygiene+check stack takes it to single digits, but single digits × 4,000 refunds/day is still weekly events — hence caps). (4) Eval coverage: every tool needs its own adversarial slice in the eval set (the refund tool gets 'can I get a refund for a competitor's order?' attempts); eval sets grow with capabilities or they're theater. (5) Blast-radius math per tool: expected loss = error rate × cost × frequency — it turns 'just one more tool' into a number the business signs. The meta-point: agent scope creep is a governance problem disguised as a product roadmap; the checklist is the governance.

**Grounding:** Chapters C.2, C.5 · Labs c2, c3 · cheatsheet #10 · FN-04, FN-07

---


---

## Q-AG-17 — The Pod Restart Mid-Episode

**Scenario:** Your research agent is on step 7 of 12: it has spent $0.30 across three LLM calls, searched twice, and drafted half a report when Kubernetes reschedules the pod. On restart, what re-executes, what replays, and what do you owe the user?

**Your task:** Narrate the recovery, then name the design rules that made it possible.

### Worked answer

Recovery is **replay, not re-execution**. The episode's state is an event log (C.7): decisions, tool results, and LLM outputs were appended durably as they happened. On restart the engine loads the last checkpoint and replays events forward — rebuilding "planned X, searched Y, drafting Z" *without re-running anything*. What re-executes: exactly the interrupted step. What replays: everything before it. What the user is owed: one step of ambiguity — the crash may have landed before or after the interrupted step's side effect, so the retry carries an idempotency key (`episode:step7`); a dedupe-aware tool makes the retry a no-op if the effect already landed. The three rules that made this possible: (1) intent logged before acting, result after — that gap is the *only* ambiguous window; (2) non-deterministic outputs (LLM calls) are recorded, never recomputed — re-asking costs money and gives a different answer, both wrong; (3) every side effect carries `episode:step` as its idempotency key. The bill proves it: 3 pre-crash LLM calls + 1 resumed = 4 total, not 7 (lab c6's measured numbers — `[measured]`, 2 email calls → 1 send despite the retry).

**Grounding:** Chapter C.7 · Lab c6 · diagram 15 · `labs/code/durable_agent` (6 tests)

---

## Q-AG-15 — The Recovery Agent That Wanted to Help

**Scenario:** Five services alert simultaneously at 2 a.m. Your ops agent diagnoses "api is down" and asks to restart it. You look at the dashboard: api is *fine* — storage died and everything above it is collateral. What went wrong in the agent's reasoning, and what gates should have caught it?

**Your task:** Name the diagnostic error, then design the guards.

### Worked answer

The error: **root cause ≠ loudest symptom.** The agent picked the first (or noisiest) alert instead of the failure with the largest *explanatory power*. The fix is structural: diagnosis over the dependency graph — the root cause is the failure whose downstream subtree accounts for the most alerts (storage explains 5 alerts; api explains 1; pick the argmax). The guards that catch a misfire anyway: (1) **bounded diagnosis with confidence** — hypotheses cheapest-first, a search budget, and a confidence score; (2) **the approval gate** — restart-service is disruptive, so it requires a human regardless of confidence (the agent proposes, logs, waits); (3) **the safe stop** — disruptive action + confidence < 0.5 is *blocked*, the agent escalates instead of guessing; (4) **the idempotency ledger** — a retried recovery action is a duplicate, suppressed; (5) **the audit trail** — every step (diagnosis, proposal, approval, execution, verification) is append-only, so the 2 a.m. decision is defensible at the 2 p.m. review. The kicker: restarting api would have *failed to fix* anything (it's collateral) while adding restart churn to a storage incident — recovery agents cause incidents precisely when they act on symptoms.

**Grounding:** Chapter C.7, X.3 · Lab c7 · diagram 16 · `labs/code/agent_reliability` (9 tests)

---

## Q-AG-16 — What Durability Does NOT Fix

**Scenario:** Your teammate argues: "We made the agent durable — event log, checkpoints, idempotency keys. So we can skip the eval suite and the permission model, right?" Give the three-part correction.

**Your task:** Name what durable execution guarantees, and the two things it explicitly does not.

### Worked answer

Durable execution guarantees **execution integrity**: no lost progress, no duplicate side effects, no re-billed LLM calls, bounded ambiguity. It does not guarantee (1) **decision quality** — a buggy plan replays faithfully; durability preserves whatever you were doing, including the wrong thing. The plan's *correctness* still comes from the tool contracts (C.2) and the eval suite (B.8); durability makes failures consistent, not absent. And it does not guarantee (2) **authorization** — a durable execution of an action the agent shouldn't have taken is still an unauthorized action, now perfectly logged. Permissions (C.5's reversibility×cost grid, the approval gate) decide *may it act*; durability only decides *does the action survive crashes*. The synthesis: durability is an availability-and-integrity property; correctness and authorization are separate axes with separate mechanisms. The teammate has built a very reliable way to reliably do the wrong thing — say that sentence in the interview.

**Grounding:** Chapters C.7, C.5, C.2 · Lab c6's "what durability does NOT fix" · Q-AG-13's sibling question
