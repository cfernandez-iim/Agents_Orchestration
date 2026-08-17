# Architecture

## Three layers, three homes

Agent behaviour is not one thing. Most confusion about "where do I change this"
comes from treating it as one thing.

```
        CONFIG                KNOWLEDGE              BEHAVIOUR
   what to look at         what to know          what to do about it
   ────────────────        ─────────────         ──────────────────
   territories             bid fit rubric        agent directives
   keywords                confidentiality       skill instructions
   rubric weights          capability statements checklists
   watched accounts        past proposals        output formats
   owner, schedule         win-loss record

   Agent Console           SharePoint            this repo
   → config/*.json         00. Agent KB          agents/ + skills/

   changes weekly          changes monthly       changes when an
                                                 agent gets it wrong
   edited by Rafa          edited by the team    edited in git
```

**The test:** adding Chile to the tender scan is a *config* change. A1's
directive is untouched, because A1's job has not changed — it still scans
enabled portals for matching notices. Only the list of portals grew.

If a change requires editing a directive, ask whether the agent's *job* really
changed, or whether you are compensating for a missing config key.

## Why knowledge is not in this repo

Because Borja and Cristian need to edit it. The bid rubric, case summaries and
win-loss entries are written by whoever ran the bid — not by whoever is
comfortable with a terminal. Put that layer behind git and it stops being
maintained, and the quality of every agent degrades with it.

Behaviour is the opposite: it is one person's job, it changes when something
goes wrong, and you need to be able to answer "what changed last Tuesday."

## The publish loop

```
   edit skills/<name>/          in this repo
        │
        ├─ ./scripts/validate.sh     structural checks
        ├─ ./scripts/build.sh <name> → dist/<name>.skill
        ├─ git commit                 the version history
        └─ upload to Claude           what the team actually uses
```

The repo is where skills are **authored and versioned**. Your Claude account is
where the team **uses** them. These are different places and they can drift —
the discipline is to commit and upload in the same sitting.

**This is a real cost of the repo.** Before, editing a skill was one step. Now
it is four. It is worth it once you are editing weekly and need history; it is
not worth it for a skill you touch twice a year.

## The dependency order

Agents are staged in waves because some depend on knowledge that does not exist
yet, not because of technical complexity.

```
Wave 0   C1  C2  C3        already live — make them mandatory gates
           │
Wave 1   A1 → A2 → R1      needs: bid fit rubric
           │
Wave 2   B1  B2            needs: target segments, named account list
         D3 → D1 → D2      needs: confidentiality rules, cleared case summaries
           │
Wave 3   A3 → A4           needs: tagged proposal library, win-loss record
         B3  C4
```

`A4` is blocked, not merely later: it needs six tagged proposals and three
win-loss entries before it can produce anything better than plausible text.

`D3` ships *with* `D2`, never after. A post writer without a confidentiality
gate is the single highest-risk configuration in this estate.

## Adding an agent

1. Write the **Definition of done** first, in one sentence
2. If that took more than one sentence, split the agent
3. Decide the role — sensor, router, worker, reviewer. If it is more than one,
   split it
4. Write **Must never** before **Must**. Prohibitions are what keep an agent safe
5. Write a worked **Output format** example. This constrains behaviour more than
   any amount of description
6. Assign an owner. An unowned agent is an abandoned agent
