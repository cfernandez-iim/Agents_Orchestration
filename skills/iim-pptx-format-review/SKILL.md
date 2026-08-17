---
name: iim-pptx-format-review
description: >
  IIM brand format review and correction for PPTX presentations.
  Use this skill whenever the user uploads a .pptx file and asks to
  review, check, reformat, fix branding, apply IIM standards, or
  mentions "format review", "brand check", "T&R format", "commercial
  format", "green format", "IIM style", "fix layout", "remove gold",
  "navy gold", "brand v2", "CM instructions", "chart colours",
  "composition", or "reorganise slides". Also trigger when the user
  asks to "clean up" or "fix" a presentation that belongs to
  Infrastructure in Motion, whether they are working in PowerPoint
  directly or have uploaded a file. This skill first fixes composition
  and layout consistency across all slides, then applies IIM brand
  colours and typography. Content is never changed — formatting only.
---

# IIM PPTX Format Review Skill

**Brand v3 · aligned to IIM Community Manager Instructions v2**

## Purpose

Review an IIM presentation in two passes:

1. **Composition pass** — fix layout, positioning, spacing, and
   visual hierarchy slide by slide. This is the priority.
2. **Brand pass** — apply the correct stream's colour palette,
   typography, chart colours, and required elements (footer, reference
   number, table styles).

Content is never changed. Data, copy, chart values, and findings
are preserved exactly.

### What changed in v3 — read before using

- **Gold `#B8922A` is retired from the Commercial stream.** CM
  Instructions v2 deleted it. Green `#3F8161` is now the only accent.
  Gold found in a Commercial deck is a FIX, not a comment.
- **Commercial navy moved** from `#1C2B3A` to `#0B1E3A`; typeface is
  now Source Serif 4 throughout.
- **The T&R client-report stream is unchanged.** CM v2 governs
  promotional material only.
- **Charts have their own sanctioned palettes** — see
  `references/charts.md`. The previous ad-hoc chart colours failed
  contrast and colour-blind separation and are retired.

---

## Step 0 — Read the rules and detect environment

Read `references/brand.md` now. Do not proceed without it.
Read `references/charts.md` if the deck contains any chart.

Then detect which environment you are in:
- **Environment A** — user has uploaded a `.pptx` file → use python-pptx
- **Environment B** — presentation is open in PowerPoint live → use Office.js

---

## Step 0b — Detect the stream. Do this before touching a colour.

IIM runs two greens: `#3F8161` (Commercial) and `#40762A` (T&R). They
are close enough that a wrong-stream recolour looks like an error and
far enough apart to be visibly wrong. **Stream detection is the highest
-risk decision in this skill.**

| Signal | Stream |
|---|---|
| Credentials, proposal, bid, pitch, one-pager, event, DD cover | **1 · Commercial** |
| T&R study, final report, working paper, technical annex, lenders' report | **2 · Client Report (T&R)** |
| Navy grounds already dominant | 1 |
| White grounds with green section rules already dominant | 2 |
| Footer reads "Infrastructure in Motion · Confidential" | 1 |
| Footer reads "Prepared exclusively for the use of…" | 2 |
| Mixed bid containing a T&R section | 1 takes precedence |

State the detected stream and the evidence before proceeding:

```
STREAM DETECTED: [1 Commercial / 2 T&R]
Evidence: [what indicated it]
```

**If the signals conflict, or the deck is roughly half and half, stop
and ask.** A wrong-stream recolour of a client-facing report is worse
than no recolour at all.

---

## PASS 1 — Composition review (always run first)

Before touching any colours or brand elements, assess the layout and
composition of every slide. This is the highest-priority pass.

### What to check on every slide

**Title position and size**
- Is the title in its expected position (top of content area)?
- Has it been moved, resized, or overlapped by other elements?
- Is the font size consistent with other slides of the same type?
- Flag if the title is missing, off-canvas, or buried under a shape.

**Content area distribution**
- Is the body content (text, charts, tables, images) well distributed
  within the available space?
- Are there large empty regions alongside crowded regions on the same
  slide?
- Are text boxes and data elements aligned to a consistent grid?
- Flag overflow: text or shapes extending beyond slide boundaries.

**Element alignment**
- Are shapes, text boxes, and charts aligned to consistent left/right/
  top/bottom edges across the slide?
- Are elements that should be in a group visually separated?
- Are there stray, orphaned, or duplicate shapes?

**Spacing consistency**
- Is the spacing between elements consistent within the slide and
  across similar slides in the deck?
- Are there collapsed or near-zero-height text boxes taking up space?

**Visual hierarchy**
- Is it immediately clear what the main message of the slide is?
- Does the title-to-body size ratio communicate hierarchy?
- Are labels, captions, and data clearly subordinate to headings?

**Consistency across slides**
- Do the same element types (titles, body boxes, footers) appear in
  the same position across all slides of the same type?
- Are font sizes for the same element type consistent slide-to-slide?

### Composition actions (apply automatically)

These fixes are safe to apply without asking:
- Restore titles to the standard position for that slide type
- Align shapes and text boxes to a consistent grid
- Remove duplicate or empty shapes
- Standardise title and body box dimensions to match the most
  common/correct instance in the deck
- Snap misaligned elements to the grid used by well-formed slides
- Remove zero-height or invisible text boxes

### Composition comments (report, do not auto-fix)

Flag these for the user — they require a content decision:
- **Font size too large for content**: "Slide 4 title is 36pt but the
  text runs to 3 lines — consider reducing to 28pt or shortening the
  title."
- **Text overflows the box**: "Slide 7 body text exceeds the text frame
  by ~2 lines — reduce font size from 14pt to 12pt, or shorten copy."
- **Content too dense**: "Slide 12 has 6 bullet points and a chart in
  the same content box — consider splitting into two slides."
- **Content too sparse**: "Slide 9 has only one line of body text —
  consider combining with adjacent slide or expanding the point."
- **Inconsistent title font size**: "Slides 3, 7, 11 use 24pt titles;
  slides 5, 8 use 32pt — recommend standardising to 24pt."

### Composition report format

After the composition pass, report before making any changes:

```
COMPOSITION REVIEW — [n] slides

SLIDE [n] · [slide title or type]
  FIX    · [element] — [what is wrong → what will be done]
  COMMENT · [element] — [observation that needs a content decision]

SLIDE [n] · ...
  PASS   · Layout and spacing consistent

CONSISTENCY NOTES
  · [any cross-slide patterns flagged]
```

Ask the user to confirm composition fixes before applying, unless they
have said "go ahead" or similar.

---

## PASS 2 — Brand review

After composition is confirmed and applied, run the brand checklist
from `references/brand.md` for the stream detected at Step 0b.

### 2a — Legacy colour sweep (always run first)

Scan every shape, text run, table cell and chart series for retired
colours. These are **always FIX, never comment**:

**In a Commercial deck**

| Found | Replace with |
|---|---|
| `#B8922A` gold as accent or label | `#3F8161` green |
| `#B8922A` gold as a fill | `#13284A` navy soft |
| `#1C2B3A` legacy navy | `#0B1E3A` |
| `#243447` legacy navy mid | `#13284A` |
| `#F7F6F3` legacy light | `#F7F5F0` |
| `#40762A` / `#088784` / `#E6EBE7` T&R colours | Commercial equivalents |

**In a T&R report**

| Found | Replace with |
|---|---|
| `#3F8161` Commercial green | `#40762A` |
| `#0B1E3A` / `#1C2B3A` navy panels | white ground |
| `#B8922A` gold as a design element | remove |

Report the sweep before applying:

```
LEGACY COLOUR SWEEP
  #B8922A found on slides 1, 3, 4, 9 (12 shapes) → #3F8161
  #1C2B3A found on slides 1–14 (backgrounds)    → #0B1E3A
```

### 2b — Typography

Commercial decks: **Source Serif 4 throughout**. Check the numerals
specifically — if a `1` reads like a lowercase letter or figures dip
below the baseline, the deck is rendering a fallback font. Report that
as MISSING rather than assuming it rendered. Any aligned column of
figures uses tabular numerals.

### 2c — Charts

If the deck contains charts, apply the sanctioned palette for the
detected stream from `references/charts.md`, in series order.

Never invent a sixth colour. A chart with more than five series is a
COMMENT recommending grouping or small multiples.

Flag as COMMENT any multi-series chart in a document likely to be
printed — lender and credit-committee material especially. The
palettes are validated for colour separation, not greyscale, so such
charts need direct labels, line styles, or texture.

Flag as FIX any dual-axis chart. Two measures of different scale become
two charts, small multiples, or an index to a common base.

### 2d — Report

Score every checklist item PASS / FIX / MISSING:

```
BRAND REVIEW — [Commercial / Client Report (T&R)]
REFERENCE: [value found, or MISSING]

PASS    · [item]
FIX     · [item] — [what is wrong → what it should be]
MISSING · [item] — [what needs to be added]
COMMENT · [item] — [needs a human decision]
```

Ask the user to confirm before applying brand fixes, unless they have
already approved both passes together.

---

## Environment A — File upload (python-pptx)

**When to use:** The user has uploaded a `.pptx` file to the chat.

### A1 — Inspect the file

```bash
extract-text <filename>.pptx
python scripts/thumbnail.py <filename>.pptx
```

Render all slides as thumbnails. Read every slide visually and via
extracted text before scoring anything.

### A2 — Apply composition fixes

Read `references/editing-guide.md` → Composition section.

Apply all safe auto-fixes. Record everything changed.

### A3 — Apply brand fixes

Read `references/editing-guide.md` → Brand section.

Apply all FIX and MISSING brand items. Record everything changed.

### A4 — Visual QA

```bash
python scripts/office/soffice.py --headless --convert-to pdf [output].pptx
pdftoppm -jpeg -r 150 [output].pdf slide
```

View every slide. Verify: no overflow, no collisions, colours correct,
footer present everywhere. Fix any regressions.

### A5 — Deliver

Save as `[original-name]-IIM-formatted.pptx`.
Present with `present_files`. Summary: items fixed, items added,
comments requiring user action.

---

## Environment B — Live PowerPoint (Office.js)

**When to use:** No uploaded file — presentation is open in PowerPoint
via Claude in PowerPoint, Cowork, or similar.

### B1 — Read the open presentation

Use Office.js to read all slides. For each slide collect:
- Slide dimensions (width, height in EMU)
- All shape positions (left, top, width, height) and z-order
- Shape type (textbox, placeholder, table, chart, image)
- Text content, font name, font size, font colour
- Shape fill colours
- Table header and row colours
- Footer text

```javascript
await PowerPoint.run(async (context) => {
  const slides = context.presentation.slides;
  slides.load('items');
  await context.sync();

  for (const slide of slides.items) {
    const shapes = slide.shapes;
    shapes.load('items');
    await context.sync();

    for (const shape of shapes.items) {
      shape.load('name,left,top,width,height,shapeType');
      if (shape.textFrame) {
        shape.textFrame.load('text');
        shape.textFrame.textRange.font.load('size,color,name,bold');
      }
      await context.sync();
    }
  }
});
```

### B2 — Apply composition fixes in place

```javascript
// Reposition a shape
shape.left = targetLeft;   // in points
shape.top  = targetTop;
shape.width  = targetWidth;
shape.height = targetHeight;

// Standardise font size across matching elements
shape.textFrame.textRange.font.size = 24;

// Delete an empty/stray shape
shape.delete();

await context.sync();
```

### B3 — Apply brand fixes in place

```javascript
// Shape background
shape.fill.setSolidColor("#40762A");

// Text colour
shape.textFrame.textRange.font.color = "#FFFFFF";

// Slide background
slide.background.fill.setSolidColor("#FFFFFF");

// Table header cell
const cell = table.getCell(0, col);
cell.format.fill.setSolidColor("#40762A");
cell.format.font.color = "#FFFFFF";
cell.format.font.bold = true;

await context.sync();
```

### B4 — Confirm completion

Report: stream, items fixed, items added, comments requiring user
action. Changes are live — no download needed.

---

## Reference files

- `references/brand.md` — IIM colour palettes, stream rules, the
  legacy remap table, and brand checklists. **Read at Step 0.**
- `references/charts.md` — the sanctioned chart palettes for both
  streams, validated for contrast and colour-blind separation. **Read
  at Step 0 whenever the deck contains a chart.**
- `references/editing-guide.md` — python-pptx and Office.js patterns
  for composition fixes, legacy colour remapping, and chart
  recolouring. Read before applying any fix.

---

## Source of truth

The Commercial stream is governed by **IIM Community Manager
Instructions v2**, held at:

```
IIMMadrid / Documentos compartidos / All / Internal IIM Files /
  Logo And CM instructions / IIM_Community_Manager_Instructions_v2.md
```

Where this skill and CM v2 disagree, **CM v2 wins** — report the
conflict rather than resolving it silently, so the skill can be
corrected rather than quietly drifting.

The T&R client-report stream is governed by this skill's
`references/brand.md` alone. CM v2 does not cover it.
