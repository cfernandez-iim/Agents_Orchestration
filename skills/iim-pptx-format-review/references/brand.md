# IIM Brand Reference

**v3 · 17 August 2026**
Supersedes v2. Aligns the Commercial stream to *IIM Community Manager
Instructions v2*. The T&R client-report stream is unchanged.

---

## What changed in v3, and why

**Gold `#B8922A` is deleted from the Commercial stream.** CM Instructions
v2 removed it: *"a second accent nobody has a rule for is how brand
systems rot."* Commercial decks now use green `#3F8161` as the only
accent, on navy or off-white grounds.

**The Commercial navy changed** from `#1C2B3A` to `#0B1E3A`, and the
typeface to Source Serif 4, both per CM v2.

**The T&R client-report stream is untouched.** CM v2 scopes itself to
LinkedIn and promotion files. Client report interiors keep the forest
green `#40762A` system that delivered clients already recognise.

**Consequence — read this carefully.** IIM now runs two different
greens: `#3F8161` (Commercial) and `#40762A` (T&R). They are close
enough to look like an error if they meet on one slide, and far enough
apart to be visibly wrong. **Stream detection is therefore the single
most important step in this skill.** Get it right before touching a
colour, and never mix the two.

---

## Two design streams

| Stream | Trigger | Ground | Accent |
|---|---|---|---|
| **1 · Commercial / External** | Credentials, proposals, bids, one-pagers, pitch and DD covers, event collateral | Navy `#0B1E3A`, or off-white `#F7F5F0` for point-of-view | Green `#3F8161` — the only accent |
| **2 · Client Report (T&R)** | Traffic & Revenue studies, final reports, working papers, technical annexes | White | Forest green `#40762A`, teal `#088784` |

**Mixed deliverables** (a bid containing a T&R section): the Commercial
system takes precedence for every slide. T&R *chart* fills may be
retained inside data sections only — see `references/charts.md`.

**If the stream is ambiguous, ask before recolouring.** A wrong-stream
recolour of a client-facing report is worse than no recolour at all.

---

## Reference number format

All IIM documents must carry:

```
IIM-[YEAR]-[MONTH]-[Report-Name]
```

- Month: always two digits (01–12)
- Report name: title-case hyphenated words, no spaces
- Examples: `IIM-2026-04-Olympus-Second-Report`, `IIM-2026-05-Broadway-Final`

Flag any document missing this reference.

---

## Stream 1 — Commercial

Governed by *IIM Community Manager Instructions v2*, held at
`IIMMadrid / All / Internal IIM Files / Logo And CM instructions/`.
Where this file and CM v2 disagree, **CM v2 wins** — report the conflict
rather than resolving it silently.

### Colours

| Role | Hex |
|---|---|
| Navy (primary ground) | `#0B1E3A` |
| Navy soft (panels, layering) | `#13284A` |
| Off-white (alternate ground) | `#F7F5F0` |
| **Green — the only accent** | **`#3F8161`** |
| White (headlines/body on navy) | `#FFFFFF` |
| Grey (footers, de-emphasis) | `#8A8F98` |

**Gold `#B8922A` must not appear anywhere.** If found, it is a FIX, not a
comment. Replace label/accent gold with green `#3F8161`; replace gold
fills with navy soft `#13284A`.

**Legacy navy `#1C2B3A` and `#243447` are retired.** Map `#1C2B3A` →
`#0B1E3A` and `#243447` → `#13284A`.

### Ground, not accent

There is one accent, so slide types are distinguished by **ground**:

- **Navy ground** — project work, credentials, events, proof points.
  The default; roughly three slides in four.
- **Off-white ground** — point of view, commentary, quotes. The lighter
  field signals "this is a view, not a mandate."

Green behaves identically on both.

### Typography

**Source Serif 4 for everything.** Georgia, Spectral, Archivo and Space
Mono are retired. If Source Serif 4 is not installed the deck will
silently fall back and every asset shifts — flag this as a MISSING item
rather than assuming it rendered.

| Voice | Spec |
|---|---|
| Display / headline | 600–700, tight tracking, sentence case |
| Big figure | 700, tabular numerals |
| Quote | 400–500 *italic* |
| Label / eyebrow | 600 UPPERCASE, tracked `+0.14em`, green `#3F8161` |
| Body | 400, line-height 1.65 |

Any aligned column of figures uses **tabular numerals**. Check the
numerals specifically: if a `1` reads like a lowercase letter or figures
dip below the baseline, the deck is on a fallback font.

### Layout

Bring colours and type into the palette. **Do not restructure slides
unless explicitly asked** — the goal is palette and typography
consistency, not imposing a template.

Where a sidebar already exists: slide number large and faded in green
top-left; section label green uppercase tracked.
Where none exists: heading in white or green; body white-on-navy, or
dark-on-light where the ground is off-white.

**Scrim rule (CM v2 §5.4):** wherever type sits over photography, a navy
scrim must sit behind it — a gradient from `rgba(11,30,58,0.85)` to
transparent. Missing scrim over photo-backed text is a FIX.

### Footer

Every slide: `Infrastructure in Motion · Confidential`
Set `white-space: nowrap`. Where it sits over an image, a scrim goes
behind the bottom band.

### PPTX checklist — Commercial

```
REF   Reference number — IIM-YEAR-MM-Name on cover slide
GOLD  NO GOLD ANYWHERE — #B8922A is retired; green #3F8161 replaces it
NAVY  Navy is #0B1E3A — legacy #1C2B3A / #243447 remapped
COV1  Cover — navy or off-white ground, firm name and title present
COV2  Cover content — firm name, document title, client, date
CON1  Contents slide — navy ground, green section labels
GRND  Ground correct — navy for project work, off-white for point-of-view only
SLD1  Content slides — colours within palette; existing layout preserved
SLD2  Slide numbers — green #3F8161 where a number element exists
SLD3  Section labels — green #3F8161, uppercase, tracked
TXT1  Body text — white on navy, sentence case, no ALL CAPS
COL1  Green usage — accents, labels, rules; never a large background fill
COL2  No off-brand colours — remove template blues, greys, stock greens
SCRM  Navy scrim behind any type sitting over photography
FONT  Source Serif 4 throughout — check numerals for fallback
NUM   Aligned figures use tabular numerals
CHRT  Charts use the Commercial chart palette — see references/charts.md
FTR   Footer every slide — "Infrastructure in Motion · Confidential"
END   Final slide — navy ground, IIM logo centred, website
XSTR  No T&R colours present — #40762A / #088784 / #E6EBE7 must not appear
```

---

## Stream 2 — Client Report: T&R

**Unchanged from v2.** This system is what delivered clients recognise.
Do not migrate it to the Commercial palette.

### Colours

| Role | Hex |
|---|---|
| Forest green | `#40762A` |
| Teal accent | `#088784` |
| Light green | `#E6EBE7` |
| White | `#FFFFFF` |
| Text primary | `#1A2A1A` |
| Text muted | `#4A5A4A` |
| Table border | `#C8D4C8` |

Gold does not appear as a design element in T&R — IIM logo context only.
Commercial green `#3F8161` must not appear either.

### Typography

- Headings: weight 600, sentence case, dark text on white
- Body: weight 400, line-height 1.7, `#1A2A1A`
- Key finding / callout: weight 600, `#40762A`
- Table headers: white text on `#40762A`, weight 600, uppercase
- Section numbers: large, bold, black — structural anchors

### Layout

Open / white structure. No split panels. No navy backgrounds.

- Content pages: white background throughout
- Cover: white left panel + right full-bleed photo + green diagonal
- Section dividers: large numeral anchor + title + 3px `#40762A` rule

### Tables

- Header row: `#40762A` fill, white text
- Alternate rows: `#E6EBE7` / white
- Border: `#C8D4C8`

### Callout boxes

- Fill: `#E6EBE7`
- Left border: 3px `#40762A`
- Key stat: `#40762A` bold

### Charts

See `references/charts.md` — the sanctioned T&R chart palette. The old
ad-hoc set (`#40762A` / `#088784` / `#8CB87A` / `#B0B8B0`) is retired: it
failed contrast and colour-blind separation, and `#8CB87A` against
`#B0B8B0` was indistinguishable to most readers.

### Footer

Every slide: `Confidential – Prepared exclusively for the use of
[Project Name] · IIM`

### PPTX checklist — T&R

```
REF   Reference number — IIM-YEAR-MM-Name on cover slide
COV1  Cover — white left panel (project name, type, date)
COV2  Cover — right full-bleed photo with green diagonal overlay
NAV   No navy panels — #1C2B3A and #0B1E3A must not appear
DIV   Section dividers — numeral anchor + title + 3px #40762A rule
BG    Content slides — white background, no coloured panels
TBL1  Table headers — #40762A fill, white text
TBL2  Table alternate rows — #E6EBE7
CAL   Callout boxes — #E6EBE7 fill, 3px #40762A left border
CHT   Charts use the T&R chart palette — see references/charts.md
GOLD  No gold design elements — #B8922A for logo only
XSTR  No Commercial colours present — #3F8161 must not appear
FTR   Footer every slide — "Confidential – Prepared exclusively for
      [Project Name] · IIM"
FONT  Sentence case headings, no ALL CAPS body
```

---

## Cross-stream contamination check

Run on every deck, both streams. These are always FIX, never comment:

| Found in a Commercial deck | Action |
|---|---|
| `#B8922A` gold | → `#3F8161` for accents; `#13284A` for fills |
| `#1C2B3A` / `#243447` legacy navy | → `#0B1E3A` / `#13284A` |
| `#40762A` / `#088784` / `#E6EBE7` T&R colours | → Commercial palette equivalents |

| Found in a T&R report | Action |
|---|---|
| `#3F8161` Commercial green | → `#40762A` |
| `#0B1E3A` / `#1C2B3A` navy panels | → white ground |
| `#B8922A` gold as a design element | remove |

If both streams' colours appear in comparable volume, **stop and ask**
which stream the deck belongs to. Do not guess.
