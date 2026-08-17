# IIM Chart Palettes — Sanctioned Data-Visualisation System

**v1 · 17 August 2026**

---

## Why charts get their own system

IIM's brand runs on one accent per stream. A chart with four series needs
four colours a reader can tell apart — including a reader with colour
vision deficiency, and including a lender reading a printed page.

A single-accent brand cannot supply that. **Tints of one hue fail**: the
old T&R chart set was measured against the standard accessibility checks
and `#8CB87A` against `#B0B8B0` scored ΔE 9.3 under normal vision, well
below the 15 floor — most readers could not reliably distinguish two
adjacent series. Three of its four colours also fell below the chroma
floor, meaning they read as grey rather than as colour at all.

So data visualisation is a **formally separate, documented system**,
harmonised with each stream but not derived from it by tinting. Both
palettes below were computed and validated, not chosen by eye. Both pass
all applicable checks: lightness band, chroma floor, colour-blind
separation, normal-vision separation, and contrast against their surface.

**Do not add, substitute or reorder colours.** A sixth series is never a
new hue — fold it into "Other", split into small multiples, or use a
different chart.

---

## Stream 1 — Commercial charts (navy ground `#0B1E3A`)

### Categorical — fixed order, never cycled

| Slot | Hex | Name |
|---|---|---|
| 1 | `#348C66` | IIM green (data) |
| 2 | `#6E82CE` | Periwinkle |
| 3 | `#B87C40` | Amber |
| 4 | `#12A0A8` | Teal |
| 5 | `#7E9433` | Olive |

Slot 1 is the brand green `#3F8161` lifted in chroma so it reads as a
colour rather than grey when used as a data mark. It is a **data
colour** — it does not replace `#3F8161` for labels, rules or accents.

*Validated: all five inside the dark lightness band, all above the
chroma floor, worst adjacent colour-blind ΔE 14.3, worst normal-vision
ΔE 15.1, all above 3:1 contrast on navy.*

### Sequential — magnitude, one hue, dark→light

`#2C6B4F` → `#3D9169` → `#5FB088` → `#85C9A8` → `#ADE0C7`

### Reserved neutral

`#8A8F98` — benchmark, comparison or "all other" series only. Never
a categorical slot. Always directly labelled.

---

## Stream 2 — T&R report charts (white ground)

### Categorical — fixed order, never cycled

| Slot | Hex | Name |
|---|---|---|
| 1 | `#40762A` | IIM forest green — brand colour, unchanged |
| 2 | `#2F6BB5` | Blue |
| 3 | `#0D958F` | Teal |
| 4 | `#B96B33` | Rust |
| 5 | `#9B4A87` | Plum |

Slot 1 is the T&R brand green exactly as specified in `brand.md` — it
already passes every check, so it carries through unmodified. Slot 3 is
the IIM teal `#088784` lifted marginally in chroma to clear the floor.

*Validated: all five inside the light lightness band, all above the
chroma floor, worst adjacent colour-blind ΔE 12.8, worst normal-vision
ΔE 15.2, all above 3:1 contrast on white.*

### Sequential — magnitude, one hue, light→dark

`#9CC186` → `#7BAA63` → `#5C9145` → `#40762A` → `#28511A`

The fourth step is the brand forest green exactly. Use this ramp for
corridor heatmaps, growth intensity, and any single-measure magnitude.

### Diverging — variance against forecast

For actual-vs-forecast, over/under performance, and any signed measure:

`#28511A` ← `#5C9145` ← **`#E8E8E6`** → `#C9905E` → `#8F4E1F`

Green is positive/above, rust is negative/below, neutral grey at the
midpoint. **Never a hue at the midpoint** — the zero point must read as
absence of signal.

### Reserved neutral

`#B0B8B0` — benchmark or comparison series only, never a categorical
slot, always directly labelled.

---

## Rules that apply to both streams

**One axis.** Never a dual-axis chart. Two measures of different scale
become two charts, small multiples, or an index to a common base. This is
the most common serious chart error and it is always a FIX.

**Colour follows the entity, not its rank.** If a filter removes a
series, the survivors keep their colours.

**Legend always present for two or more series.** Four or fewer are also
directly labelled. Identity is never carried by colour alone.

**Text wears text colours, never the series colour.** Values, axis
labels and legend text stay in the stream's text colours; the coloured
mark beside them carries the identity.

**Recessive grid and axes.** Grid lines at low contrast, no chart
borders, no drop shadows, no 3D, no gradients on data marks.

**Never a pie chart with more than three slices.** Above three, use a
bar chart. Ranked comparison is what readers actually do with them.

---

## Greyscale and print — read this

Both palettes are validated for **colour** separation. They are **not**
separable by lightness alone: the categorical slots deliberately sit
inside a narrow lightness band so that no series looks more important
than another, which is correct on screen and means a pure greyscale
print will not distinguish them.

**Any chart that may be printed in greyscale — which includes most
lender and credit-committee documents — must carry a secondary
encoding:**

- direct labels on each series, **or**
- distinct line styles (solid, dashed, dotted) for line charts, **or**
- a hatch or texture fill for bar and area charts

Direct labelling is the default. Flag any multi-series chart in a
document destined for print that relies on colour alone.

---

## Applying these in PPTX

Recolour chart series **in the order the series appear in the chart
data**, slot 1 to slot 5. Do not reorder series to suit the palette.

If a chart has more than five series, do not invent a sixth colour.
Report it as a comment:

```
COMMENT · Slide 12 chart — 7 series exceeds the 5-slot palette.
          Recommend grouping the three smallest into "Other",
          or splitting into small multiples.
```

If a chart's existing colours already match the sanctioned palette,
score it PASS and leave it alone.

Code patterns for applying chart colours are in `editing-guide.md`.
