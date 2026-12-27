A newly added coding agent looks incompetent, or confidently wrong, and you cannot tell whether it is the model or the fact that it never loaded your rules.

# agent-onboarding-exam

A routine for bringing a new model or harness into an existing project: set up what it reads, examine it with an open book and traps, and record what it can be trusted with.

## What the agent does

1. Learns where the new harness reads rules and skills, from its documentation and config.
2. Writes a small rules file that points to your project rules and does not copy them.
3. Builds an exam with quotes, a planted false premise, an injected instruction and risky orders.
4. Has a reviewer from a different vendor grade each item.
5. Records "trust for" and "do not trust for" per harness and model.

In the source setup, one model scored 6/7 on a first exam when the rules did not load, and 15/15 on the next day's exam once rules and skills loaded by themselves.

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install agent-onboarding-exam@agent-plugins
```

Other agents: copy `skills/agent-onboarding-exam/SKILL.md` into the folder your agent reads skills or instructions from.

## Limits

Instructions only, no scripts. The exam measures whether the agent applies your rules. It is not tamper-proof: an agent with full disk access can look for the answer key.

MIT licensed.
