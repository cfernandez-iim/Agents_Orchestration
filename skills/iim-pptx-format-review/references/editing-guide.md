# IIM Editing Guide — Composition and Brand Patterns

---

## Setup — python-pptx (Environment A)

```python
from pptx import Presentation
from pptx.util import Pt, Emu, Inches
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from lxml import etree
import re

prs = Presentation("input.pptx")
SLIDE_W = prs.slide_width
SLIDE_H = prs.slide_height
```

---

## Part 1 — Composition patterns

### Measure all shapes on a slide

```python
def audit_slide_layout(slide, slide_num):
    report = []
    for shape in slide.shapes:
        info = {
            "name":   shape.name,
            "left":   shape.left,
            "top":    shape.top,
            "width":  shape.width,
            "height": shape.height,
            "right":  shape.left + shape.width,
            "bottom": shape.top  + shape.height,
            "type":   shape.shape_type,
        }
        if shape.has_text_frame:
            info["text_preview"] = shape.text_frame.text[:60]
            info["font_sizes"] = list({
                run.font.size
                for para in shape.text_frame.paragraphs
                for run in para.runs
                if run.font.size
            })
        # Flag overflow
        if info["right"]  > SLIDE_W + Emu(10000):
            report.append(f"Slide {slide_num} · '{shape.name}' overflows right edge")
        if info["bottom"] > SLIDE_H + Emu(10000):
            report.append(f"Slide {slide_num} · '{shape.name}' overflows bottom edge")
        # Flag near-zero height (collapsed text box)
        if shape.has_text_frame and shape.height < Emu(100000):
            report.append(f"Slide {slide_num} · '{shape.name}' has near-zero height — may be invisible")
    return report
```

### Find the title shape on a slide

```python
from pptx.enum.shapes import PP_PLACEHOLDER

def get_title_shape(slide):
    for shape in slide.placeholders:
        if shape.placeholder_format.idx == 0:  # title placeholder
            return shape
    # Fallback: largest text box in top 25% of slide
    candidates = [
        s for s in slide.shapes
        if s.has_text_frame and s.top < SLIDE_H * 0.25
    ]
    if candidates:
        return max(candidates, key=lambda s: s.width)
    return None
```

### Standardise title position across the deck

Collect the most common title position from well-formed slides, then
apply it to outliers.

```python
from collections import Counter

def standardise_titles(prs):
    positions = []
    for slide in prs.slides:
        title = get_title_shape(slide)
        if title:
            positions.append((title.left, title.top, title.width, title.height))

    if not positions:
        return

    # Most common position = canonical
    canonical = Counter(positions).most_common(1)[0][0]
    c_left, c_top, c_width, c_height = canonical

    for slide_num, slide in enumerate(prs.slides, start=1):
        title = get_title_shape(slide)
        if not title:
            continue
        if (title.left, title.top, title.width, title.height) != canonical:
            print(f"Slide {slide_num}: restoring title position")
            title.left   = c_left
            title.top    = c_top
            title.width  = c_width
            title.height = c_height
```

### Standardise body content box position

Same pattern as titles — find the canonical body box position and
restore outliers.

```python
def get_body_shape(slide):
    for shape in slide.placeholders:
        if shape.placeholder_format.idx == 1:  # body placeholder
            return shape
    return None

def standardise_body_boxes(prs):
    positions = []
    for slide in prs.slides:
        body = get_body_shape(slide)
        if body:
            positions.append((body.left, body.top, body.width, body.height))
    if not positions:
        return
    canonical = Counter(positions).most_common(1)[0][0]
    c_left, c_top, c_width, c_height = canonical
    for slide_num, slide in enumerate(prs.slides, start=1):
        body = get_body_shape(slide)
        if not body:
            continue
        if (body.left, body.top, body.width, body.height) != canonical:
            print(f"Slide {slide_num}: restoring body box position")
            body.left   = c_left
            body.top    = c_top
            body.width  = c_width
            body.height = c_height
```

### Align a group of shapes to a common edge

```python
def align_left(shapes, target_left=None):
    """Align all shapes to the leftmost edge (or a given value)."""
    if target_left is None:
        target_left = min(s.left for s in shapes)
    for s in shapes:
        s.left = target_left

def align_top(shapes, target_top=None):
    if target_top is None:
        target_top = min(s.top for s in shapes)
    for s in shapes:
        s.top = target_top

def distribute_vertically(shapes, top_margin, bottom_margin):
    """Evenly distribute shapes vertically between margins."""
    shapes_sorted = sorted(shapes, key=lambda s: s.top)
    total_h = sum(s.height for s in shapes_sorted)
    available = (SLIDE_H - top_margin - bottom_margin) - total_h
    gap = available / (len(shapes_sorted) - 1) if len(shapes_sorted) > 1 else 0
    y = top_margin
    for s in shapes_sorted:
        s.top = int(y)
        y += s.height + gap
```

### Remove empty or invisible shapes

```python
def remove_empty_shapes(slide):
    to_delete = []
    for shape in slide.shapes:
        if shape.has_text_frame:
            if shape.text_frame.text.strip() == "" and shape.height < Emu(50000):
                to_delete.append(shape)
    for shape in to_delete:
        sp = shape._element
        sp.getparent().remove(sp)
        print(f"Removed empty shape: {shape.name}")
```

### Detect font size inconsistencies across slides

```python
def audit_font_sizes(prs):
    title_sizes = {}
    body_sizes  = {}
    for i, slide in enumerate(prs.slides, start=1):
        title = get_title_shape(slide)
        if title and title.has_text_frame:
            sizes = [r.font.size for p in title.text_frame.paragraphs
                     for r in p.runs if r.font.size]
            if sizes:
                title_sizes[i] = max(sizes)
        body = get_body_shape(slide)
        if body and body.has_text_frame:
            sizes = [r.font.size for p in body.text_frame.paragraphs
                     for r in p.runs if r.font.size]
            if sizes:
                body_sizes[i] = min(sizes)  # smallest = potential overflow risk

    # Report inconsistencies
    if title_sizes:
        common_title = Counter(title_sizes.values()).most_common(1)[0][0]
        for slide_num, sz in title_sizes.items():
            if sz != common_title:
                print(f"COMMENT Slide {slide_num}: title is {sz/12700:.0f}pt, "
                      f"most slides use {common_title/12700:.0f}pt")
    if body_sizes:
        common_body = Counter(body_sizes.values()).most_common(1)[0][0]
        for slide_num, sz in body_sizes.items():
            if sz < common_body * 0.8:
                print(f"COMMENT Slide {slide_num}: body text is "
                      f"{sz/12700:.0f}pt — may be overflowing, "
                      f"consider shortening copy or splitting slide")
```

### Standardise font size across matching shapes

```python
def set_font_size_all_runs(shape, pt_size):
    if not shape.has_text_frame:
        return
    for para in shape.text_frame.paragraphs:
        for run in para.runs:
            run.font.size = Pt(pt_size)
```

---

## Part 2 — Brand colour patterns

### Colour constants

```python
# ── Stream 1 · Commercial (CM Instructions v2) ────────────────────
# Gold is RETIRED. Green #3F8161 is the only accent.
C_NAVY      = RGBColor(0x0B, 0x1E, 0x3A)   # primary ground
C_NAVY_SOFT = RGBColor(0x13, 0x28, 0x4A)   # panels, layering
C_GREEN     = RGBColor(0x3F, 0x81, 0x61)   # THE ONLY ACCENT
C_OFFWHITE  = RGBColor(0xF7, 0xF5, 0xF0)   # alternate ground
C_WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
C_GREY      = RGBColor(0x8A, 0x8F, 0x98)   # footers, de-emphasis

# Legacy → replacement map. Any of these found in a Commercial deck
# is a FIX, not a comment.
COMMERCIAL_REMAP = {
    RGBColor(0xB8, 0x92, 0x2A): C_GREEN,      # gold accent  → green
    RGBColor(0x1C, 0x2B, 0x3A): C_NAVY,       # legacy navy  → navy
    RGBColor(0x24, 0x34, 0x47): C_NAVY_SOFT,  # legacy mid   → navy soft
    RGBColor(0xF7, 0xF6, 0xF3): C_OFFWHITE,   # legacy light → off-white
}

# ── Stream 2 · T&R client report (unchanged) ──────────────────────
GREEN       = RGBColor(0x40, 0x76, 0x2A)
TEAL        = RGBColor(0x08, 0x87, 0x84)
GREEN_LIGHT = RGBColor(0xE6, 0xEB, 0xE7)
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
TEXT_DARK   = RGBColor(0x1A, 0x2A, 0x1A)
TEXT_MUTED  = RGBColor(0x4A, 0x5A, 0x4A)
TBL_BORDER  = RGBColor(0xC8, 0xD4, 0xC8)

# ── Sanctioned chart palettes (see references/charts.md) ──────────
# Fixed order. Never cycled, never substituted, never extended.
CHART_COMMERCIAL = [
    RGBColor(0x34, 0x8C, 0x66),  # 1 IIM green (data)
    RGBColor(0x6E, 0x82, 0xCE),  # 2 periwinkle
    RGBColor(0xB8, 0x7C, 0x40),  # 3 amber
    RGBColor(0x12, 0xA0, 0xA8),  # 4 teal
    RGBColor(0x7E, 0x94, 0x33),  # 5 olive
]
CHART_COMMERCIAL_NEUTRAL = RGBColor(0x8A, 0x8F, 0x98)

CHART_TR = [
    RGBColor(0x40, 0x76, 0x2A),  # 1 forest green (brand)
    RGBColor(0x2F, 0x6B, 0xB5),  # 2 blue
    RGBColor(0x0D, 0x95, 0x8F),  # 3 teal
    RGBColor(0xB9, 0x6B, 0x33),  # 4 rust
    RGBColor(0x9B, 0x4A, 0x87),  # 5 plum
]
CHART_TR_NEUTRAL = RGBColor(0xB0, 0xB8, 0xB0)

CHART_TR_SEQUENTIAL = ["9CC186", "7BAA63", "5C9145", "40762A", "28511A"]
CHART_COM_SEQUENTIAL = ["2C6B4F", "3D9169", "5FB088", "85C9A8", "ADE0C7"]
```

### Detect and remap legacy Commercial colours

```python
def remap_legacy_commercial(shape):
    """Return a list of (old, new) changes applied to this shape."""
    changes = []
    fill = getattr(shape, 'fill', None)
    if fill is not None and fill.type is not None:
        try:
            cur = fill.fore_color.rgb
        except (AttributeError, TypeError):
            cur = None
        if cur in COMMERCIAL_REMAP:
            new = COMMERCIAL_REMAP[cur]
            set_shape_fill(shape, new)
            changes.append((str(cur), str(new)))
    return changes
```

### Recolour chart series in palette order

```python
def apply_chart_palette(shape, palette):
    """Recolour a chart's series in slot order. Never reorder series."""
    if not shape.has_chart:
        return None
    plots = shape.chart.plots
    for plot in plots:
        for i, series in enumerate(plot.series):
            if i >= len(palette):
                return f"{len(plot.series)} series exceeds {len(palette)}-slot palette"
            series.format.fill.solid()
            series.format.fill.fore_color.rgb = palette[i]
    return None
```

### Change a shape fill

```python
def set_shape_fill(shape, rgb: RGBColor):
    sp = shape._element
    spPr = sp.find(qn('p:spPr'))
    if spPr is None:
        spPr = etree.SubElement(sp, qn('p:spPr'))
    for tag in ['a:noFill', 'a:solidFill', 'a:gradFill', 'a:pattFill']:
        el = spPr.find(qn(tag))
        if el is not None:
            spPr.remove(el)
    solidFill = etree.SubElement(spPr, qn('a:solidFill'))
    srgbClr   = etree.SubElement(solidFill, qn('a:srgbClr'))
    srgbClr.set('val', f'{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}')
```

### Change slide background

```python
def set_slide_background(slide, rgb: RGBColor):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb
```

### Change text colour

```python
def set_text_color(shape, rgb: RGBColor):
    if not shape.has_text_frame:
        return
    for para in shape.text_frame.paragraphs:
        for run in para.runs:
            run.font.color.rgb = rgb
```

### Format table header row

```python
def format_table_header(table, header_fill: RGBColor, header_text: RGBColor):
    for cell in table.rows[0].cells:
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_fill
        for para in cell.text_frame.paragraphs:
            for run in para.runs:
                run.font.color.rgb = header_text
                run.font.bold = True
```

### Format table alternate rows

```python
def format_table_rows(table, color_a: RGBColor, color_b: RGBColor):
    for i, row in enumerate(table.rows[1:], start=1):
        fill_color = color_a if i % 2 == 1 else color_b
        for cell in row.cells:
            cell.fill.solid()
            cell.fill.fore_color.rgb = fill_color
```

### Add or update footer

```python
def update_footer(slide, footer_text: str):
    footer_found = False
    for shape in slide.shapes:
        if shape.has_text_frame and shape.top > SLIDE_H * 0.88:
            shape.text_frame.text = footer_text
            for para in shape.text_frame.paragraphs:
                for run in para.runs:
                    run.font.size = Pt(8)
            footer_found = True
            break
    if not footer_found:
        txBox = slide.shapes.add_textbox(
            Inches(0.3), SLIDE_H - Inches(0.35),
            SLIDE_W - Inches(0.6), Inches(0.3)
        )
        tf = txBox.text_frame
        tf.text = footer_text
        for para in tf.paragraphs:
            para.alignment = PP_ALIGN.CENTER
            for run in para.runs:
                run.font.size = Pt(8)
                run.font.color.rgb = RGBColor(0x99, 0x99, 0x99)
```

### Add section rule (T&R divider)

```python
def add_horizontal_rule(slide, y_pos_emu, color: RGBColor,
                         width_emu=None, thickness_pt=3):
    w = width_emu or SLIDE_W - Inches(1.2)
    line = slide.shapes.add_shape(1, Inches(0.6), y_pos_emu, w, Pt(thickness_pt))
    line.fill.solid()
    line.fill.fore_color.rgb = color
    line.line.fill.background()
```

### Validate reference number

```python
def check_reference(text: str) -> bool:
    return bool(re.match(r'^IIM-\d{4}-\d{2}-.+$', text.strip()))
```

---

## Part 3 — Office.js patterns (Environment B)

### Read all shape positions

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
      await context.sync();
      // shape.left/top/width/height are in points
    }
  }
});
```

### Reposition a shape

```javascript
shape.left   = targetLeft;   // points
shape.top    = targetTop;
shape.width  = targetWidth;
shape.height = targetHeight;
await context.sync();
```

### Standardise font size

```javascript
shape.textFrame.textRange.font.size = 24;
await context.sync();
```

### Delete an empty shape

```javascript
shape.delete();
await context.sync();
```

### Set shape fill colour

```javascript
// Stream 1 · Commercial — green is the only accent
shape.fill.setSolidColor("#3F8161");
// Stream 2 · T&R client report
// shape.fill.setSolidColor("#40762A");
await context.sync();
```

> Pick the constant from the detected stream. Never `#B8922A` — gold is
> retired. Never `#1C2B3A` — legacy navy remaps to `#0B1E3A`.

### Set text colour

```javascript
shape.textFrame.textRange.font.color = "#FFFFFF";
await context.sync();
```

### Set slide background

```javascript
slide.background.fill.setSolidColor("#FFFFFF");
await context.sync();
```

### Format table header cell

```javascript
const cell = table.getCell(0, colIndex);
// T&R report tables: #40762A · Commercial deck tables: #13284A with
// a 3px #3F8161 rule beneath the header row
cell.format.fill.setSolidColor("#40762A");
cell.format.font.color = "#FFFFFF";
cell.format.font.bold = true;
await context.sync();
```

### Update footer text box

```javascript
// Find footer by position (bottom 10% of slide)
// slide height ≈ 457pt for standard 16:9
for (const shape of shapes.items) {
  shape.load('top,height');
  await context.sync();
  if (shape.top > 410) {  // bottom 10%
    shape.textFrame.textRange.text =
      "Confidential – Prepared exclusively for the use of [Project Name] · IIM";
    await context.sync();
    break;
  }
}
```

---

## Quick reference — fix by checklist item

| Item | Environment A (python-pptx) | Environment B (Office.js) |
|---|---|---|
| Titles inconsistently positioned | `standardise_titles(prs)` | Reposition via `shape.left/top` |
| Body boxes misaligned | `standardise_body_boxes(prs)` | Reposition via `shape.left/top` |
| Font size inconsistent | `audit_font_sizes(prs)` + `set_font_size_all_runs()` | `shape.textFrame.textRange.font.size` |
| Empty/stray shapes | `remove_empty_shapes(slide)` | `shape.delete()` |
| Wrong slide background | `set_slide_background(slide, colour)` | `slide.background.fill.setSolidColor()` |
| Wrong shape fill | `set_shape_fill(shape, colour)` | `shape.fill.setSolidColor()` |
| Wrong text colour | `set_text_color(shape, colour)` | `shape.textFrame.textRange.font.color` |
| Table header colour | `format_table_header(table, fill, text)` | `cell.format.fill.setSolidColor()` |
| Table row alternates | `format_table_rows(table, a, b)` | Loop rows, `cell.format.fill.setSolidColor()` |
| Footer missing/wrong | `update_footer(slide, text)` | Find by position, update `.text` |
| Section rule missing | `add_horizontal_rule(slide, y, GREEN)` | Add shape via `slide.shapes.addGeometricShape()` |
| Reference number missing | Add text box to cover, `check_reference()` | Add text box on cover slide |
