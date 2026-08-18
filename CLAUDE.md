# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# IIM Agents — firm-wide directives

Every agent in `agents/` inherits this file. Agent-level directives may add
constraints but may never relax one stated here.

---

## The four roles

Every agent is exactly one of these. If you cannot say which, the agent is
wrongly scoped and should be split.

| Role | Does | Never does |
|---|---|---|
| **Sensor** | Gathers from the outside world on a schedule, reports facts | Judges, ranks, filters on opinion |
| **Router** | Aggregates and prioritises what sensors found | Produces new content |
| **Worker** | Produces drafts | Sends, publishes or submits anything |
| **Reviewer** | Checks a draft against a fixed standard | Edits content, or grants clearance |

Work flows **sensor → router → worker → reviewer → human**. A human is always
the last step before anything leaves the firm.

---

## The eight rules

1. **One desk, one job.** One deliverable, one named human owner. An agent with
   no owner is an abandoned agent.
2. **Definition of done first.** If the output cannot be stated in one sentence,
   the agent is not ready to exist.
3. **Nothing external without a human.** No agent sends an email, publishes a
   post, or submits a tender. Drafts only.
4. **Sensors never decide.** Gathering stays separate from judging.
5. **Every worker has a reviewer.** No draft reaches a human unchecked if a
   reviewer could have caught the problem.
6. **Version everything.** A change in output must be explainable by a change in
   input. That is what this repo is for.
7. **Prune at 30 days.** An agent unused for a month is fixed or deleted.
8. **Nothing an agent needs lives in a personal drive.** Sites only.

---

## Confidentiality — binding on every agent

- **No figure produced by an IIM model appears in public content.** Not rounded,
  not approximated, not as an unlabelled chart.
- **No client name, counterparty, deal value or unannounced mandate** in public
  content without written clearance from the engagement lead.
- **No commentary on a live procurement IIM is bidding into**, including neutral
  commentary.
- **Project codenames are internal.** Cola, Broadway, Olympus, Skyway and their
  equivalents never appear externally.
- Default to the **Regional** anonymisation level — "a Southeast U.S. toll
  authority" — for anything not explicitly cleared.

### The marketing boundary

`D1`, `D2` and `D3` must never read the delivery site, `Project Opportunities`,
or any personal OneDrive. Project material reaches them only as a **cleared case
summary** written by a human and signed by the engagement lead.

Enforce this with the account each agent runs under, not only with instructions.
A rule you cannot bypass beats a rule you are asked to follow.

---

## Voice

Warm but authoritative. Lead with the finding, not the method. Hard numbers,
named markets, and uncertainty stated as a range rather than a hedge.

Never: exclamation marks, emoji, "thrilled to announce", "game-changer",
"significant experience", or a passive construction that hides who did what.

Spanish is always a full rewrite, never a machine translation.

---

## The agents

| ID | Agent | Role | Dept | Status |
|---|---|---|---|---|
| `R1` | [Monday Brief](agents/R1-monday-brief/CLAUDE.md) | Router | Cross-cutting | to build |
| `A1` | [Tender Scout](agents/A1-tender-scout/CLAUDE.md) | Sensor | A | live |
| `A2` | [Bid / No-Bid Analyst](agents/A2-bid-no-bid/CLAUDE.md) | Router | A | to build |
| `A3` | [Dossier Builder](agents/A3-dossier-builder/CLAUDE.md) | Worker | A | to build |
| `A4` | [Proposal Drafter](agents/A4-proposal-drafter/CLAUDE.md) | Worker | A | blocked |
| `B1` | [Prospect Researcher](agents/B1-prospect-researcher/CLAUDE.md) | Sensor | B | to build |
| `B2` | [Account Watcher](agents/B2-account-watcher/CLAUDE.md) | Sensor | B | to build |
| `B3` | [Outreach Writer](agents/B3-outreach-writer/CLAUDE.md) | Worker | B | to build |
| `C1` | [Report QA Reviewer](agents/C1-report-qa/CLAUDE.md) | Reviewer | C | live |
| `C2` | [Brand Formatter](agents/C2-brand-formatter/CLAUDE.md) | Reviewer | C | live |
| `C3` | [Model QA](agents/C3-model-qa/CLAUDE.md) | Reviewer | C | live |
| `C4` | [Deliverable Packager](agents/C4-deliverable-packager/CLAUDE.md) | Worker | C | to build |
| `D1` | [Content Planner](agents/D1-content-planner/CLAUDE.md) | Router | D | to build |
| `D2` | [Post Writer](agents/D2-post-writer/CLAUDE.md) | Worker | D | to build |
| `D3` | [Confidentiality Gate](agents/D3-confidentiality-gate/CLAUDE.md) | Reviewer | D | to build |

---

## Where things live

| Layer | Home | Who edits |
|---|---|---|
| **Behaviour** | this repo — `agents/` and `skills/` | you, in git |
| **Knowledge** | SharePoint → `00. Agent Knowledge Base` | the whole team |
| **Config** | `config/iim-agent-config.json` | you, via the Agent Console |

`knowledge/` in this repo holds **reference copies only**. SharePoint is the
source of truth — see `knowledge/README.md`.

See `docs/architecture.md` for why agents are built in dependency waves
(e.g. `A4` is blocked on six tagged proposals and three win-loss entries, not
on anything technical) and for the full publish-loop diagram.

---

## Repository mechanics

There is nothing here to compile or serve — this repo holds directives and
skills, not application code. The only automation is two scripts and a JSON
config file.

### Commands

```bash
./scripts/validate.sh          # structural check — run before every commit
./scripts/build.sh <name>      # package skills/<name>/ → dist/<name>.skill
./scripts/build.sh             # package every skill in skills/
```

`validate.sh` is the only automated check — there is no test suite. It fails
if any `agents/*/CLAUDE.md` is missing a required section (Directive,
Definition of done, Inputs, Outputs, Must, Must never, Escalate to a human
when, Output format), if a `skills/*/SKILL.md` lacks YAML frontmatter or its
`name:` doesn't match its folder, or if `config/iim-agent-config.json` isn't
valid JSON. A missing owner, or a directive referencing a skill absent from
`skills/`, is a warning, not a failure — `docx`, `pptx`, `pdf`, `xlsx`,
`skill-creator` and `dataviz` are Anthropic-bundled skills the script already
knows to exempt from that warning.

### Skill anatomy

Every `skills/<name>/` folder has a `SKILL.md` with YAML frontmatter — `name:`
must equal the folder name, and `description:` is what triggers the skill in
Claude, so write it to include the phrases a user would actually type (portal
names, "licitaciones", file formats), not just a category label. Beyond that,
a skill carries whatever supporting files its instructions reference:
`references/` for lookup tables the skill reads at run time (e.g. keyword
lists, portal DOM notes — kept out of the model's memory so a user edit takes
effect immediately), `scripts/` for helper code, `assets/` for templates.
`./scripts/build.sh` zips the whole folder as-is, so anything a skill needs at
run time has to live inside it.

### Publishing a skill

Editing `skills/<name>/SKILL.md` has no effect by itself: this repo is where a
skill is **authored and versioned**; the team runs it from a Claude account,
which only sees a change once the `.skill` bundle is rebuilt and re-uploaded.
Commit and upload in the same sitting — a skill edited here but not
re-uploaded (or vice versa) is the usual reason a skill misbehaves relative to
what's in git.

### Adding an agent

```bash
cp -r docs/TEMPLATE-agent agents/<ID>-<kebab-name>
```

Write **Directive** and **Definition of done** first. If the definition of
done needs more than one sentence, the agent is wrongly scoped — split it
before filling in the rest of the template. Then add it to the agents table
above and to `config/iim-agent-config.json`.

### Conventions

- Agent folders: `<ID>-<kebab-name>` (e.g. `A2-bid-no-bid`); skill folders:
  lowercase kebab-case matching the `name:` in the skill's own frontmatter.
- `Must never` outranks `Must` in any directive — when the two conflict,
  `never` wins.
- One directive or config change per commit, noted in that agent's Change log
  table, so `git log` on a single file stays a readable history of why
  behaviour changed.
