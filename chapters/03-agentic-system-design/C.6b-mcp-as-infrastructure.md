---
chapter_id: "C.6b"
title: "MCP as Infrastructure: Servers, Transports, and the Ops Reality"
topic: "Tool protocols in production"
track: agentic
bloom_stage: ["understand", "apply", "analyze", "evaluate"]
est_read_minutes: 18
prerequisites: ["C.2", "C.5"]
teaching_goal: "Describe the MCP architecture (hosts, clients, servers), name what a production MCP server owes its callers, and identify the operational risks (versioning, security surface, resource exhaustion) that a demo setup hides."
primary_diagram: "diagrams/05-multi-agent.md"
status: stable
last_updated: 2026-12-13
---

# C.6b — MCP as Infrastructure

**Where this sits.** [C.2](./C.2-the-tools-in-the-toolbox.md) taught *why* a tool protocol matters and how to design tool schemas. This companion chapter is the **systems layer**: once tools ride a standard protocol, you inherit a standard *architecture* — servers, transports, capability negotiation — and a standard set of production problems. Read this after C.2, when you're asking "okay, but how do we actually run this?"

**The story.** Your team wrote three agents over a year. Each one wired its own tools: one with hand-rolled JSON-over-HTTP, one with a function-calling shim, one by pasting API keys into prompts (please no). A new intern asks which of the nine internal "search the wiki" tools they should use, and the honest answer is: whichever one the agent you're extending happened to build. This is the pre-protocol world. The Model Context Protocol (MCP, open-sourced by Anthropic in November 2024) proposes the fix: **one protocol, many servers, any client** — "USB-C for tools," as C.2 said. What the slogan doesn't say: USB-C also gave the industry a *ports committee* — version negotiation, power-delivery profiles, certified cables. The protocol is the beginning of the engineering, not the end.

## The architecture in one diagram (draw it)

```
 agent host (the app: IDE, chat, CI bot)
   └─ MCP client (one per server; speaks the protocol)
        └─ MCP server (the adapter you write)
             ├── tools   (actions the model can invoke)
             ├── resources (data the model can read)
             └── prompts   (canned workflows the server offers)
```

Three roles, cleanly split: the **host** owns the model and the loop; the **client** is the protocol endpoint *inside* the host (one per server connection); the **server** is the adapter exposing some capability — a database, the filesystem, Jira, your wiki. The separation is the entire value: the *wiki team* writes one server; *every* agent in the company can then use the wiki without the wiki team knowing anything about agents.

**Transports.** The protocol defines two: **stdio** (the server runs as a local subprocess — one user, one machine; zero network surface) and **Streamable HTTP** (the server is a network service — shared, remote, authenticated). The transport decision *is* the security-posture decision, which is the next section.

## What a production MCP server owes its callers

A demo server answers happy-path requests. A production server signs up for the same contract your favorite API does, plus protocol-specific clauses:

1. **Honest capability metadata.** The server declares its tools, their schemas, and their costs at connection time; clients route accordingly. A server that underdeclares is invisible; one that overdeclares is a trap (tools that exist but fail — worse than tools that don't exist, because the model wastes turns discovering it).
2. **Errors as data, episodes preserved.** [Lab c2](../../labs/track-c/lab-c2/README.md)'s rule transfers verbatim: return `isError: true` payloads the model can read and route around; never crash the connection. A tool that throws kills the whole agent episode for one bad input.
3. **Bounded responses.** The token-budget consciousness from the tool contract (item 6) becomes protocol-critical at scale: a `read_wiki_page` server that returns 40KB when the model needs 2KB taxes *every* conversation it touches. Summaries with pagination refs are a server-side obligation.
4. **Version negotiation.** The protocol includes version exchange — use it. A client pinned to `2025-06-18` against a server speaking `2025-11-25` should degrade explicitly (unsupported features named) rather than subtly (half-working calls).

## The ops reality (what demos hide)

- **The trust boundary moves.** With stdio, the boundary is the user's machine (a local server can read local files — that's the point, and also the attack surface). With Streamable HTTP, the boundary is the network: now the server needs authn (who's calling), authz (which tools may *this* agent call — the [c2 grid](../../labs/track-c/lab-c2/README.md) enforced per-principal), and rate limiting (one misbehaving agent must not starve the others — the [noisy-neighbor problem](./C.5-the-guardrail-problem.md)).
- **Injection inherits a new channel.** Indirect prompt injection now flows through *resources*: a wiki page an MCP server returns can carry instructions addressed to the model. The [context-hygiene layer](../../labs/track-c/lab-c3/README.md) (retrieved content is data, never instructions) is an MCP-server obligation too — the server should mark resource content as untrusted, and the host should wrap it.
- **Resource exhaustion is a fleet problem.** N agents × M servers = N×M processes or connections. Stdio means a subprocess per agent per server (fine for one developer's laptop; a surprise on a CI fleet). Shared HTTP servers centralize the load — and the blast radius: one wedged server now hangs *every* agent that connects, which is why server-side timeouts and client-side circuit breakers ([Q-BR-11](../../interview-prep/06-classical-bridge-questions-round2.md)'s discipline) are part of "running MCP," not optional extras.
- **The registry question.** Six months in, the org has forty servers. *Who lists them? Who says a server is production-grade?* The boring answer — a catalog with owners, health, and per-team permissions (the same governance as [internal APIs](../../docs/PHILOSOPHY.md)) — beats the fancy answer (auto-discovery of anything on the network, which is how you get an agent happily using someone's abandoned prototype).

## Evaluate — when *not* to use MCP

The protocol earns its complexity when tools are **shared across hosts** or **provided by other teams**. It's overkill when one agent has three private, stable tools — a hundred lines of JSON-schema dispatch is less to own than a protocol server. In interviews, the winning shape is always: *"the boundary I'd standardize is the one multiple teams share; the boundary inside one agent I'd leave boring."*

## Explain it back (60 seconds)

Host/client/server — who owns what? Why does the transport choice (stdio vs HTTP) determine the security posture? Name two obligations a production MCP server owes that a demo doesn't. And the eval question: *how would you test an MCP server?* (Same as any API — contract tests on schema honesty, fault-injection on the error paths, load tests for the noisy-neighbor math — plus one protocol-specific case: version-skew behavior.)

## Where this connects

- **Read:** [C.2](./C.2-the-tools-in-the-toolbox.md) (the tool contract this builds on) · [C.5](./C.5-the-guardrail-problem.md) (the guardrail layer that wraps it) · [C.6](./C.6-the-agent-that-drives-your-computer.md) (a computer-driving agent is the highest-stakes MCP consumer).
- **Do:** [Lab c2](../../labs/track-c/lab-c2/README.md) (the six-item contract — items 2, 3, and 6 are protocol clauses in disguise) · [Lab c3](../../labs/track-c/lab-c3/README.md) (injection through the resource channel).
- **Perform:** [Q-AG-4/5](../../interview-prep/04-agentic-questions.md) (tool contracts and failures) — plus the mock 12 platform question: *which capabilities get protocol-ized first?*

## References

- Anthropic (Nov 2024), "Introducing the Model Context Protocol" — the announcement and spec links: https://www.anthropic.com/news/model-context-protocol
- MCP specification (versioned, maintained in the open): https://modelcontextprotocol.io — the 2025-06-18 and 2025-11-25 revisions referenced above are documented there.
- Course primary sources policy: [`docs/CITATIONS.md`](../../docs/CITATIONS.md) — this chapter cites only the protocol's own materials plus internal chapters/labs; no third-party benchmarks were relied on.
