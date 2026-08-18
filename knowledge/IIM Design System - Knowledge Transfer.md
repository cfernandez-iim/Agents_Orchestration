# Infrastructure in Motion — Design System Knowledge Transfer

**Firm.** Infrastructure in Motion (IIM) — strategic and financial advisory across transportation and energy infrastructure: express/managed lanes, toll roads, traffic & revenue (T&R) studies, project finance, technical due diligence, commercial advisory. U.S., Spain and Europe, Latin America and rest of the world.

**One surfaces the system serves:** LinkedIn square posts (4 formats + caption formula).
---

## 1. The system in one line

Navy field, green hairline, one serif statement, numbers in the accent. Nothing else.

---

## 2. Colour tokens

```css
/* Core brand */
--iim-navy: #0B1E3A;         /* primary base — a background far more than a text colour */
--iim-navy-mid: #0E2647;     /* photo band base */
--iim-navy-weave-a: #12294D; /* placeholder weave, light stripe */
--iim-navy-weave-b: #0E2340; /* placeholder weave, dark stripe */
--iim-green: #3F8161;        /* DEFAULT accent */
--iim-green-light: #7FB89B;  /* green accent TEXT on navy */

/* Neutrals — all warm-tinted; a cool or pure grey is out of system */
--iim-cream: #EDEAE1;        /* light page background */
--iim-paper: #FBFAF6;        /* input / inset surface */
--iim-white: #FFFFFF;        /* card surface */
--iim-ink: #16202E;          /* body text on light */
--iim-slate: #5B5F66;        /* secondary text on light */
--iim-warm-grey: #8A8578;    /* labels, meta */
--iim-muted: #A39C8C;        /* hints, disabled */
--iim-line: #E2DDD0;         /* border on cream */
--iim-line-soft: #EFECE2;    /* divider inside cards */
--iim-line-cool: #EEF0F2;    /* divider on white / feed */
--iim-cream-text: #F5F2EA;   /* body text on navy */

/* Alphas — transparency does the work extra colours would */
--iim-green-a08: rgba(63,129,97,.08);  --iim-green-a50: rgba(63,129,97,.50);
--iim-cream-a86/a82/a72/a68/a55/a22: rgba(245,242,234, …);  /* text hierarchy on navy */
--iim-navy-a75: rgba(11,30,58,.75);   --iim-navy-a30: rgba(11,30,58,.30);

/* Semantic aliases — green default */
--accent: var(--iim-green);
--accent-text: var(--iim-green-light);
--accent-rule: var(--iim-green-a50);
--accent-tint: var(--iim-green-a08);
--accent-on-dark: var(--iim-green-light);  /* accent read AS TEXT on navy */
--accent-deco: .45;                        /* opacity for decorative accent marks */
--surface-dark/light/card/inset: navy / cream / white / paper;
--text-heading/body/secondary/label: navy / ink / slate / warm-grey;
--text-on-dark: cream-text;  --text-on-dark-secondary: cream-a72;
--border-default: line;  --border-subtle: line-soft;
```

**Rules.**
- Two-and-a-half colours only. Accent covers ~5% of surface area — if a layout
  looks green, it is wrong.
- Accent appears only as: eyebrow text, hairline rules, metric left-borders, the
  big number, the footer company name.
- **Contrast rule (important):** solid green on navy is 2.71:1 — fine for a rule,
  a 2px metric border or a 228px numeral; far too low for 15–26px tracked labels.
  Anything accent-coloured that is *read as text* on navy uses `--accent-on-dark`
  (green-light, 5.55:1;). Decorative marks
  (quote glyph, outlined cover circles) use `--accent-deco` opacity so green carry equal visual weight.
- Light surfaces are cream with white cards, never grey.

---

## 3. Type

Two faces, no third. **Spectral** (serif) carries every *statement*: deck titles,
section headlines, pull quotes, project titles, serif metric numerals.
**Archivo** carries everything *functional*: eyebrows, metric labels, body,
footers, UI. The contrast between them IS the typographic identity — a headline in
Archivo reads as a different company.

Weights: Spectral 600/700 only. Archivo 400 body, 500 meta, 600 labels, 700
eyebrows/bold, 800 **only** for full-scale numerals. Spectral italic unused.

```css
--font-display: Spectral, Georgia, 'Times New Roman', serif;
--font-sans: Archivo, system-ui, -apple-system, 'Helvetica Neue', sans-serif;

/* Slide / 1920×1080 — dramatic and gapped, not a smooth ramp */
hero 130 · cover 104 · h2 78 · h3 46 · lead 34 (Archivo 400) · body 26 · caption 21 · eyebrow 20
/* 1080×1080 social */
number 228 (Archivo 800) · quote 68 (Spectral 600) · title 66 · lead 44 · metric 46
· body 26 · pill 20 · eyebrow 20 · footer 18 · metric-label 15
/* Print (Letter) */
cover 64 · h1 34 · h2 24 · h3 17 · body 12pt · caption 9.5pt · eyebrow 11
/* UI */ 18 / 14 / 12.5 / 10

/* Line heights */ display 1.05 · headline 1.14 · body 1.45 · loose 1.6 · tight 1.2
/* Tracking */ slide eyebrow .24em · card label .16em · post eyebrow .20em
· metric label .09em · large Spectral -.015em · Archivo 800 numerals -.02em
```

There is deliberately nothing between headline and body. Minimums are hard: 26px
on a 1920 slide, 12pt in print.

**Casing.** Sentence case for headlines and body. UPPERCASE + wide tracking only
for eyebrows, metric labels, footer company name — structural, never emphasis.
Title Case only in proper names. No ALL-CAPS words inside a sentence.

---

## 4. Layout, spacing, chassis

```css
/* Rhythm — irregular by design; copy exact values, do not snap to 4px */
6 · 8 · 10 · 14 · 18 · 20 · 26 · 34 · 40 · 44 · 56 · 72 · 90 · 120
/* Frame margins — contractual */
post 72px (all sides) · slide 120px horizontal / 100px vertical (90 on splits) · doc 0.9in
/* Radii */ 8 inputs · 12 inset · 16–18 cards · 999px pills (date/location only)
/* Rules */ 1px hairline · 2px metric left border · 3px section underline & attribution dash · 6px event bar / card top border
/* Elevation — navy-tinted, never black */
card: 0 1px 2px rgba(0,0,0,.06), 0 12px 30px rgba(11,30,58,.10)
lift: 0 24px 60px rgba(11,30,58,.22)
```

**Every frame is the same three-part chassis:** logo top-left, eyebrow label
top-right, hairline footer rule at the bottom carrying the URL left and the
company name right in tracked uppercase. Content occupies the middle. Margins are
never crossed except by a deliberate full-bleed photo band.

Split layouts: fixed-width visual against a flexible text column, 80px gap. Card
grids 3-up or 4-up, 36–40px gaps. Content blocks top-aligned *and* bottom-anchored
— e.g. Spotlight copy sits at the top of its box, metrics pin to the bottom, so
the row of numbers lands on the same baseline regardless of title length.

**Cards:** white on cream, radius 16–18px, **no border and no shadow** inside a
slide — separation comes from the cream gap. A 6px navy top border marks a card as
one item in an enumerated set. Nothing is square-cornered except full-bleed bands;
nothing is a circle except step numerals and the feed avatar.

**Backgrounds:** flat colour fields, full stop. No gradient backgrounds, no blobs,
no patterns. Three exceptions only: (1) protection gradient (navy 50% →
transparent → solid navy) over a photo so logo and copy stay legible; (2) very
large outlined circles at 16–22% accent, bleeding off a *title slide* corner only;
(3) a diagonal weave of two navy tones as a photo placeholder — must never survive
into a published artifact.

**No backdrop blur anywhere.** Transparency is for text hierarchy on navy and
hairline rules, never frosted glass.

---

## 5. Motion and interactive states

Motion is restrained to near-absence. Slides do not animate in; the deck cuts.
UI transitions are 120–180ms opacity and colour only, `cubic-bezier(.2,.6,.2,1)`.
No bounce, scale-in, parallax, or scroll reveals. If something must draw
attention it does so by being large, not by moving.

- Hover (light): background → `--iim-paper`, border → `--accent`; text-only
  controls slate → navy.
- Hover (navy): accent text → `--accent-text`; nothing lightens by opacity.
- Press: fill darkens toward navy. No transform.
- Focus: border becomes `--accent` at full strength — no glow, ring or halo.
- Selected: solid navy fill, white text — selection is solid, not a tint.
- Disabled: `--iim-muted` on `--iim-paper`, no opacity fade.

---

## 6. Iconography — deliberately icon-free

No pictograms anywhere in the brand. The vocabulary is typography, rules and
numerals, and that austerity is a defensible brand decision: a report that argues
with numbers should not decorate itself.

- `→` (Archivo 700, accent) opens a guidance or rule line.
- `↳` opens a metric in caption copy.
- `✓` / `✕` only in explicit do/don't columns (accent / 50% cream).
- Numerals in circles (92px navy circle, Spectral 700 accent numeral) for process steps.
- Rules and bars do the labelling work an icon would do elsewhere.
- **Emoji: never** — posts, decks, documents.
- If a future data tool genuinely needs UI icons: Lucide, stroke-width 1.5,
  20/24px, `currentColor`. Flagged substitution — never in a post, deck or report.

**Logo.** Two lockups only: white for navy/photo surfaces, black for
cream/white/accent surfaces. 44px tall on the 1080 square, 52px on a 1920 slide,
36–40px on a document header. Always top-left at the frame margin. Never below
28px, never recoloured, rotated, or on a busy photo area without the protection
gradient. No full-colour or stacked lockup exists.

---

## 7. Voice and content

**Voice: the analyst who has read the model.** Confident, specific, unhurried.
Authority comes from numbers and from naming the thing precisely — never from
adjectives. Sounds like the person in the room who is quietly certain.

- **Person.** "We" / "our advisory team" for the firm. "You" for the reader,
  sparingly, always as a direct question. Never "I". Never third-person
  self-reference ("Infrastructure in Motion is pleased to announce…") — press
  release register, explicitly out of voice.
- **Openings.** A hook that could stand alone as a headline — a question or a
  number. Never a greeting, never a preamble.
  - ✓ "How do you price a 40-mile express lane so it stays free-flowing at rush hour?"
  - ✓ "Most infrastructure projects don't fail in construction. They fail in the model."
  - ✓ "$1.2B in infrastructure advised across two continents."
  - ✕ "Hi everyone! We're excited to share…"
- **Sentence shape.** Short declaratives, often in pairs where the second turns
  the first. Em dashes attach qualifiers. Colons/semicolons rare. Two sentences is
  the working maximum for a body paragraph.
- **Numbers are the argument.** `40 mi`, `$1.2B`, `28%`, `October 14–16, 2026`.
  Currency abbreviates (B, M) — never `1,200,000,000`. Ranges use an en dash.
  Every metric is paired with an uppercase Archivo label; a number without a
  stated meaning does not ship.
- **CTA.** Exactly one ask per artifact — either an invitation to reply or an
  instruction to act. Never both.
- **Hashtags (LinkedIn).** A fixed set of six, this order, no others:
  `#Infrastructure #ProjectFinance #TollRoads #ExpressLanes #DueDiligence #StrategicAdvisory`
- **Bilingual.** English default; Spanish is a straight translation of the same
  structure, never a looser rewrite. Numbers keep U.S. formatting in both.
- **Document register.** Same voice, minus question openings: a T&R section opens
  with its finding, then supports it. Replace hedging ("it is possible that", "we
  believe") with stated confidence intervals and named assumptions.

---

## 8. Component inventory (16)

**core/** `EyebrowLabel` · `SectionHeading` · `Button` · `Pill` · `Card` ·
`FooterRule` · `LogoLockup`
**post/** `PostFrame` · `MetricBlock` + `MetricRow` · `StatDisplay` · `QuoteBlock` ·
`PhotoBand`
**document/** `DocumentCover` · `DocumentHeader` · `DataTable` · `Callout`

Slide archetypes (1920×1080), seven: title · section divider · metrics ·
statement · comparison · data · closing.

UI kits: LinkedIn (four square formats in-feed with captions) · T&R report
(Letter: navy cover + numbered interior page) · Proposal (Letter, green variant:
cover + scope/fees page).

---

## 9. Known gaps — carry these forward

1. **Fonts are matched, not licensed.** Spectral and Archivo from Google Fonts.
   They match the source artifacts exactly, but if IIM licenses a bespoke pairing,
   swap in real `@font-face` rules.
2. **Print surfaces are proposed, not recreated.** No real T&R report or proposal
   PDF was available; the document kits extend the foundations logically. Check
   against a real deliverable before use.
3. **No photography.** Every image position is a placeholder. Real project imagery
   would materially change how Spotlight and cover layouts read.
4. **One logo pair only.** No favicon, no stacked or full-colour lockup, no
   clear-space diagram from the brand owner.
