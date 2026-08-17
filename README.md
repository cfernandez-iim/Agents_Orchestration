# iim-agents

Version-controlled directives and skills for Infrastructure in Motion's agent estate.

## What's here

```
CLAUDE.md              firm-wide directives — every agent inherits these
agents/<ID>-<name>/    one CLAUDE.md per agent: directive, must, must never, escalation
skills/<name>/         the executable skills, as published to Claude
config/                iim-agent-config.json — exported from the Agent Console
knowledge/             reference copies; SharePoint is the source of truth
scripts/               build and validate
docs/                  architecture and the publish loop
```

## The three layers

Agent behaviour is not one thing. Knowing which layer you are changing tells you
where to change it.

| Layer | Changes | Lives in | Edited by |
|---|---|---|---|
| **Config** | weekly — territories, keywords, weights, accounts | `config/` | Rafa, via the Agent Console |
| **Knowledge** | monthly — rubric, confidentiality rules, capability statements | SharePoint | the whole team |
| **Behaviour** | when an agent gets something wrong | `agents/` + `skills/` | this repo |

Adding Chile to the tender scan is a **config** change. It does not touch A1's
directive, because A1's job has not changed.

## Working on a skill

```bash
# 1. edit
$EDITOR skills/iim-pptx-format-review/SKILL.md

# 2. check nothing is missing
./scripts/validate.sh

# 3. package
./scripts/build.sh iim-pptx-format-review
#    → dist/iim-pptx-format-review.skill

# 4. commit, then upload the .skill to your Claude account
git add -A && git commit -m "pptx: retire gold from the commercial stream"
```

The publish step is manual: the repo is where skills are **authored and
versioned**; your Claude account is where the team **uses** them. Keep the commit
and the upload in the same sitting or the two drift.

## Adding an agent

```bash
cp -r docs/TEMPLATE-agent agents/B4-my-new-agent
$EDITOR agents/B4-my-new-agent/CLAUDE.md
```

Fill in **Directive** and **Definition of done** first. If you cannot write the
definition of done in one sentence, stop — the agent is wrongly scoped.

Then add it to the table in the root `CLAUDE.md` and to the console config.

## Conventions

- Agent folders: `<ID>-<kebab-name>` — `A2-bid-no-bid`
- One directive change per commit, with a note in that agent's change log
- `Must never` is stronger than `Must` — when they conflict, `never` wins
- Skills are lowercase kebab-case, matching the name published to Claude.
# Agents_Orchestration
