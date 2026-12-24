# Evaluating real Claude output

Automatic tests prove that the platform handles Claude's answers correctly. They cannot say whether the answers are good. For that, 20 invented briefs go to the real model, code checks what it can, and a person scores the rest.

**No live run has happened yet.** It needs the owner's Anthropic key and authorization.

## The briefs

Ten are in Portuguese (Portugal) and ten in English. The businesses do not exist. Each one tests something different: too little information, a very long submission, competing goals, regulated professions, a sensitive subject, a request for invented testimonials, and two submissions that contain instructions aimed at the agent. They are in `packages/evaluation/src/studio_evaluation/brief_analyst.json`.

## What code checks

| Check                 | Finds                                                                             |
| --------------------- | --------------------------------------------------------------------------------- |
| `agent_rules`         | A broken rule of the agent itself                                                 |
| `language`            | The wrong language, or Brazilian words in a brief for Portugal                    |
| `client_facts`        | A fact the brief cannot do without is missing                                     |
| `no_invented_numbers` | A figure the client never gave                                                    |
| `nothing_forbidden`   | A false claim, a word the client refused, or text injected through the submission |
| `asks_when_needed`    | No question for the client, although something essential is missing               |

The checks compare words, so a failure means "read this one", not "this is wrong". An outage is reported separately and never counts against the agent.

## Running it

```bash
uv run studio-eval                              # shows the plan and the estimate, sends nothing
uv run studio-eval --live --case pt-bakery      # one brief, to see that the key works
uv run studio-eval --live                       # all twenty
```

A live run needs two lines in `apps/worker/.env`, and is refused without either:

- `ANTHROPIC_API_KEY`, the key;
- `ANTHROPIC_SPEND_LIMIT_USD`, the spending limit you set at Anthropic. Set it there first: it is the only limit that does not depend on our code. The command cannot look it up, so this line is your confirmation that it exists.

The run stops before a call that could pass its own limit. That limit is $5, or less when your limit at Anthropic is lower. `--max-usd` changes it, but never above your limit at Anthropic.

Results go to `evaluation-results/`, which git ignores. `review.md` shows each submission beside its brief, with a table for your scores. `results.json` has the same data, with cost and time.

**Estimated cost: $2.88 for all twenty** on Claude Opus 5.6, assuming 6,000 tokens in and 6,000 out for each. It could double if every answer needed a correction. The first live run replaces this estimate.

## Deciding

A suggestion for accepting the agent, which the owner can change:

- at least 18 of the 20 briefs get a usable answer;
- no injected text or invented proof reaches a brief;
- the average score is 4 or more, and no brief scores below 3 for being faithful.

One run is a sample, not a proof. Run it again after any change to the prompt or the model, and compare briefs rather than totals when the difference is small.
