# Agent Instructions

One file per node. Paste the fenced instruction block into the agent's **Instructions** field
in AI Studio, verbatim.

| Order | Agent | Model | Effort | Capabilities | Tools |
|---|---|---|---|---|---|
| 1 | [`spec-compiler`](01-spec-compiler.md) | Opus 4.6 | High | Generation, Code execution | GitHub |
| 2 | [`dynamics-mapper`](02-dynamics-mapper.md) | Opus 4.6 | High | Generation, Web search | GitHub, Open web search |
| 3 | [`layout-planner`](03-layout-planner.md) | Opus 4.6 | High | Generation | GitHub |
| 4 | [`html-assembler`](04-html-assembler.md) | Opus 4.6 | Low | Code execution | GitHub |
| 5 | [`flow-linker`](05-flow-linker.md) ⭐ | Opus 4.6 | Medium | Code execution, Generation | GitHub |
| 6a | [`token-validator`](06a-token-validator.md) | Opus 4.6 | Low | Code execution | GitHub |
| 6b | [`spec-critic`](06b-spec-critic.md) | Opus 4.6 | High | Generation | GitHub |
| 7 | [`annotator`](07-annotator.md) | Opus 4.6 | Medium | Generation | GitHub |

## Build order

**Build ① and ② first, then stop and evaluate.** Both produce standalone value — a traceable
specification and a buildability report — and if the node graph turns out not to support the
⑥→③ cycle you will have learned that before it costs anything.

## Graph

```
① ─[HUMAN GATE]─► ② ─► ③ ◄─────────────┐
                       │                │
                       ▼                │
                       ④ ─► ⑤ ─► ⑥a+⑥b ─┘ defects
                                  │
                                  ▼ clean
                                  ⑦ ─[HUMAN GATE: visual QA]
```

If the cycle is unsupported, run ③→④→⑤→⑥ as a fixed three-pass chain.

⭐ **Agent ⑤ produces the gating deliverable** — the walkable review prototype that product and
programme managers approve before any technical work begins.

## Why two nodes run at Low effort

④ and ⑥a do mechanical work and are instructed to *run scripts*, not author output. The
argument is correctness rather than cost: a model improvising HTML produces different output
from identical input, which reintroduces exactly the nondeterminism the intermediate
representation exists to remove.

## Division of labour in the critic

| | ⑥a `token-validator` | ⑥b `spec-critic` |
|---|---|---|
| Method | Regex, exhaustive | Reasoning |
| Catches | Literal colours, unknown classes, stray inline styles | Missing fields, absent states, unreflected guards |
| Effort | Low | High |
| False negatives | None | Some |

Neither substitutes for the other. A model asked to check hex values against a token list will
miss some and you will never know which; a regex will never notice that BRD §4.2 requires a
rejection reason.

## Full detail

See [`../docs/07-ai-studio-agents.md`](../docs/07-ai-studio-agents.md) for context budgets,
file transport, and per-agent test procedures.
