# Research basis — where this method comes from

The method in this skill is distilled from public research and engineering
writing, then hardened in production use. What we rejected defines it as
much as what we adopted. Each entry: the source, and what we took.

## Goal contracts and judged termination

- [Follow a goal (OpenAI)](https://learn.chatgpt.com/use-cases/follow-goals)
  — goals, required reading, verification, checkpoints, and stop conditions
  belong in one done-contract. We took the contract shape; production use
  added the binding rules in
  [Claude Code goal/loop](claude-code-goal-loop.md): a judge must be bound
  to machine oracles, not prose.

## Durable execution and resumability

- [Effective harnesses for long-running agents (Anthropic)](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
  — a fresh context resumes from files and progress records, not from
  memory. The root of [Ledger patterns](ledger-patterns.md).
- [Durable execution and persistence (LangGraph)](https://docs.langchain.com/oss/python/langgraph/persistence)
  — design resume points and make side effects idempotent.
- [Running agents (OpenAI Agents SDK)](https://openai.github.io/openai-agents-python/running_agents/)
  — keep execution state, turn limits, and resume separate from results.

## Orchestration

- [How we built our multi-agent research system (Anthropic)](https://www.anthropic.com/engineering/multi-agent-research-system)
  — orchestrator-worker division, parallel exploration, observability, and
  end-state evaluation together.
- [Magentic-One](https://arxiv.org/abs/2411.04468) — the orchestrator keeps
  a progress ledger and replans on error. Kin to the three-plane truth and
  the materialized cursor. Its progress ledger pairs a machine answer with
  a narrative reason per question; without the ledgers, task performance
  drops 31% in ablation.

## Evaluation and truthful stopping

- [Demystifying evals for AI agents (Anthropic)](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
  — judge the final environment state with multiple graders, not the
  agent's claims. The root of the acceptance conjunction and truthful
  terminal reports.

## Meta-prompting

- [Meta-Prompting](https://arxiv.org/abs/2401.12954) — a conductor
  decomposes the problem, writes distinct expert prompts, and verifies the
  integration. The root of contract compilation and worker briefs.

## Observability and run logs

- [Effective context engineering for AI agents (Anthropic)](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
  — agents persist structured notes outside the context window and read
  them back to continue; subagents return condensed summaries, not
  transcripts.
- [GenAI agent spans (OpenTelemetry semantic conventions)](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md)
  — event records carry identity, correlation, time, and outcome fields;
  message contents are opt-in, not collected by default. We took the
  field classes and the conservative content default for the loop log.
- [Langfuse data model](https://langfuse.com/docs/observability/data-model)
  — observation → trace → session layering with parent pointers; every
  record carries its correlation attributes.
- [ralphex](https://github.com/umputun/ralphex) — a community harness
  whose status surface is an append-only progress file the user can
  tail, plus plan checkboxes; no fixed-interval reporting.

## Community loop harnesses

- [Ralph](https://github.com/iannuttall/ralph) and
  [Loopgen](https://github.com/pro-vi/loopgen) — fresh iterations, file and
  Git memory, a finite acceptance inventory.

## Rejected on evidence

1. **Completion tokens.** A completion signal the executor issues itself is
   not an oracle. Completion is the evaluation of a declared acceptance
   conjunction, nothing less.
2. **Unbounded identical fan-out.** Mass-parallel copies of one prompt
   duplicate findings and add coordination cost. Fan out only across
   distinct lenses or roles.
3. **Prose-reinterpreting judges** (added from production). A terminator
   that re-reads narrative text invents new requirements and can deadlock a
   session. Bind judges to the enumerated machine oracles.
