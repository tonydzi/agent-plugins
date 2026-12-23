The script worked the day you wrote it, then it broke silently and nobody remembers how to fix it.

# test-and-passport

Before a script, hook or routine goes into daily use, the agent gives it a regression test and a repair passport.

## What the agent does

1. For a fix, writes the failing check first, on the broken code.
2. Walks ten test classes, including repeat calls, parallel writers, loud refusal and "zero results is not health".
3. Proves the test suite really collects the new test.
4. Breaks the part on purpose to see the test turn red.
5. Writes a short passport: what it does, who calls it, how to tell it broke, how to fix it by hand.
6. Reports pass and fail counts, not "tests written".

## Install

Claude Code:

```
/plugin marketplace add tonydzi/agent-plugins
/plugin install test-and-passport@agent-plugins
```

Other agents: copy `skills/test-and-passport/SKILL.md` into the folder your agent reads skills or instructions from.

## Limits

Instructions only, no scripts. It uses the test runner your project already has.

MIT licensed.
