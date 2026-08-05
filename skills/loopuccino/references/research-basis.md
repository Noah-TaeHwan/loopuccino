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
- [Durable execution and breakpoints (LangGraph)](https://langchain-ai.github.io/langgraph/concepts/breakpoints/)
  — design resume points and make side effects idempotent.
- [Running agents (OpenAI Agents SDK)](https://openai.github.io/openai-agents-python/running_agents/)
  — keep execution state, turn limits, and resume separate from results.

## Orchestration

- [How we built our multi-agent research system (Anthropic)](https://www.anthropic.com/engineering/multi-agent-research-system)
  — orchestrator-worker division, parallel exploration, observability, and
  end-state evaluation together.
- [Magentic-One](https://arxiv.org/abs/2411.04468) — the orchestrator keeps
  a progress ledger and replans on error. Kin to the three-plane truth and
  the materialized cursor.

## Evaluation and truthful stopping

- [Demystifying evals for AI agents (Anthropic)](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
  — judge the final environment state with multiple graders, not the
  agent's claims. The root of the acceptance conjunction and truthful
  terminal reports.

## Meta-prompting

- [Meta-Prompting](https://arxiv.org/abs/2401.12954) — a conductor
  decomposes the problem, writes distinct expert prompts, and verifies the
  integration. The root of contract compilation and worker briefs.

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
