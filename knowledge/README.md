# knowledge/ — reference copies only

**SharePoint is the source of truth.** These are read-only copies so that agent
directives can point at something concrete, and so a reviewer can see what an
agent was reading at a given commit.

Canonical location:

```
IIMMadrid / Documentos compartidos / All / 00. Agent Knowledge Base /
  01. Commercial Rules/     Bid_Fit_Rubric · Confidentiality_Rules · Target_Segments
  02. Capability Library/   Capability_Statements · Case Summaries/
  03. Proposal Library/     Proposal_Library_Index
  04. Win-Loss Record/      Win_Loss_Log
  05. House Style/          House_Style_Guide
  06. Agent Register/       Agent_Register · Agent_Data_Access_Map · iim-agent-config.json
```

## Why knowledge does not live in this repo

Borja, Cristian and anyone else who writes a case summary or a win-loss entry
should not need a terminal. Knowledge is the layer the whole team edits — putting
it behind git guarantees it stops being maintained.

Behaviour is different: it is yours, it changes when an agent gets something
wrong, and it genuinely needs diffs.

## Refreshing the copies

Copy from SharePoint and commit, noting the date. Do not edit here — an edit in
this folder will be silently overwritten and will never reach the agents.
