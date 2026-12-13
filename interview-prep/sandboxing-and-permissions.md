# Sandboxing & Permissions — The Deep Dive Behind the c2 Grid

**Companion to [Lab c2](../labs/track-c/lab-c2/README.md) and [Q-AG-6](./04-agentic-questions.md).** The lab's permission grid (read / write / money / irreversible → who approves each) is the *decision table*; this page is the *mechanics*: what "sandboxed" concretely means for an agent, the four isolation patterns, and the levels of enforcement (because a permission that's only a prompt is not a permission).

## Why agents need this more than classic software

A classic service does what *its code* says. An agent does what *a model* decides — and the model reads inputs you don't control (retrieved pages, user text, tool results). That combination — **non-deterministic control flow over attacker-influenceable content** — is the entire reason agent sandboxing isn't just "reuse your API's authz." The threat isn't only a malicious user; it's a *legitimate* user whose retrieved document contains injected instructions ([Lab c3](../labs/track-c/lab-c3/README.md)).

## The four isolation patterns (pick by blast radius)

| Pattern | What it is | Suits | Fails at |
|---|---|---|---|
| **Tool-level scoping** | The dangerous tool simply doesn't exist for this agent | The default answer; "no refund tool, nothing to hijack" | Anything that genuinely needs the capability |
| **Credential scoping** | The tool exists but with a scoped credential (read-only DB user; sandbox repo; allowance-capped wallet) | Most real systems — scope > permission-prompt | Credentials that were never actually scoped (audit this) |
| **Execution sandbox** | Code/actions run in a constrained environment: container, egress-blocked network, resource limits, no host mounts | Coding agents, computer-use, any `run_this` tool | Data exfiltration through allowed channels (the prompt IS an egress channel) |
| **Human-in-the-loop gate** | High-risk actions queue for a person | Money, irreversible ops, prod access | Alert fatigue — a gate clicked 50×/day is not a gate (cap and batch) |

The senior move in an interview is stating the order: **scope first, sandbox second, gate last.** Gates are the most expensive and least reliable layer; every capability you scope away is a whole class of attacks that never reach the gate.

## Enforcement levels (the honesty test)

A "permission" exists at exactly one of these levels — name yours:

1. **Prompt-level** ("you may not refund customers" in the system prompt) — *not a control*; it's a suggestion to a statistical process. Fine as defense-in-depth; fatal as the only layer.
2. **Client-level** (the host checks the tool call against a policy before executing) — the real workhorse; the [c2 grid](../labs/track-c/lab-c2/README.md) enforced in code.
3. **Server/credential-level** (the tool's own backend enforces scope regardless of caller) — the only layer that survives a *compromised* client; you want money and irreversible actions here.
4. **Environmental** (the sandbox itself: no network egress, readonly FS) — the floor under everything.

The pattern to steal: **policy-as-data.** The permission grid lives as a config (per agent, per tool, per principal), enforced at level 2, *mirrored* at level 3 — so an audit can diff what agents may do vs. what credentials allow. When those two drift apart, that's your security finding before it's your incident.

## The coding-agent special case (the pattern interviewers now ask)

A coding agent is the maximum-risk instance: arbitrary code, attacker-readable context (issues!), and attractive targets (secrets in env, the repo's own CI). The shipped pattern stacks all four levels:

- **Workspace container** (fresh, no host mounts, resource-capped)
- **Egress allowlist** (package registry: yes. Random webhook: no) — and remember *the prompt is an egress channel*: data can be smuggled into a subsequent `fetch` a reviewer won't read
- **Scoped token** (one repo, one branch, short TTL — never a user's full PAT)
- **PR gate** (nothing merges without human review; the agent never holds merge rights)

Say those four bullets in order and the "how would you actually secure it" follow-up is already answered.

## Two failure modes worth naming

- **The confederated request:** attacker gets the agent to perform an action *through another human* ("please email ops and ask them to run this") — bypassing every technical gate by routing through a trusted identity. Mitigations train on the *shape* (the agent relaying urgent instructions to other humans is a flag), not the payload.
- **Scope ratchet:** day 1 the scoped credential has one permission; by Q4 "temporary" escalations made it broad. Mitigation is boring: scope TTLs and a monthly diff of granted vs. used permissions (the same drift monitoring your [X.1 observability](../chapters/04-cross-cutting/X.3-the-stethoscope-on-the-system.md) chapter teaches, pointed at authz).

## Explain it back

The 60-second version: *the grid decides who approves; scoping decides what exists; credentials decide what's possible; sandboxes decide what's reachable; gates decide what's stopped in time.* Five different questions, five different answers — and an interviewer asking "how do you secure an agent?" is really asking whether you know those are different questions.

**Grounding:** Lab c2 (the grid) · Lab c3 (injection — the threat model) · C.5 (guardrails) · Q-AG-6/12 · [mock 12](./mock-interviews/mock-12-agent-platform-infra.md) (the platform's permission service).
