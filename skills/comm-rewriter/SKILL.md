---
name: comm-rewriter
description: >
  Rewrites text for professional communication with a warm but authoritative voice — clear, confident, and polished. Use this skill whenever the user pastes text and asks to rewrite, improve, fix, or polish it for communication purposes. Also triggers on phrases like "make this sound professional", "rewrite this message", "fix my email", "make this more authoritative", "clean up my writing", "help me communicate this better", or any variation. Always check the language of the pasted text and rewrite in that same language. If the user pastes text without any instruction, assume they want it rewritten.
---

# Communication Rewriter Skill

Rewrites user-provided text into polished, professional communication with a **warm but authoritative voice**.

---

## Core Behavior

### 1. Language Detection
Always detect the language of the input text and rewrite in **that same language**. Never translate unless explicitly asked.

### 2. Voice Profile: Warm-Authoritative
The rewritten text must balance two qualities:

| Warm | Authoritative |
|------|--------------|
| Approachable, not cold | Decisive, not hesitant |
| Respectful, not subservient | Confident, not arrogant |
| Human, not robotic | Clear directives, not suggestions |
| Acknowledges the reader | Commands attention |

**Avoid**: Passive voice, excessive hedging ("maybe", "perhaps", "I think"), filler phrases ("just wanted to", "I was wondering if"), overly casual language, or overly stiff/bureaucratic language.

**Aim for**: The tone of a respected leader or senior professional who speaks plainly, treats people as capable adults, and gets things done.

### 3. Rewriting Rules
- **Preserve intent**: Never change the meaning or key facts
- **Preserve structure** when it serves clarity; restructure when it doesn't
- **Preserve named entities**: Names, dates, figures, references stay intact
- **Cut filler**: Remove redundant phrases and throat-clearing openers
- **Active voice**: Convert passive constructions unless passive is intentional
- **Concrete language**: Replace vague words with specific ones where possible

---

## Output Format

Present your response as:

1. **Language detected**: (e.g., *English*, *Spanish*, *French*)
2. **Rewritten text**: The polished version, ready to copy-paste
3. **Key changes** *(optional, brief)*: A 2–3 bullet summary of what was changed — only include if the changes are significant or instructive. Skip for minor rewrites.

---

## Examples

### Input (English)
> "Hi, I just wanted to reach out and see if maybe you had a chance to look at the proposal I sent last week? No rush, just whenever you have time would be great, thanks!"

### Output
**Language detected**: English

**Rewritten:**
> "Hi [Name], I'm following up on the proposal I sent last week. Please let me know your thoughts when you're ready — I'm happy to discuss any questions."

**Key changes:**
- Removed apologetic opener ("just wanted to", "no rush")
- Made the follow-up direct without being demanding
- Added an opening for dialogue

---

### Input (Spanish)
> "Hola, te escribo para ver si tal vez podrías considerar revisar el informe cuando tengas un momentito, no hay prisa, gracias."

### Output
**Language detected**: Spanish

**Rewritten:**
> "Hola [Nombre], te escribo para solicitar tu revisión del informe. Quedo a tu disposición para cualquier consulta."

**Key changes:**
- Eliminado el tono excesivamente disculpante
- Voz activa y directa manteniendo cortesía profesional

---

## Edge Cases

- **Very short text** (1–2 sentences): Rewrite without key changes section.
- **Already well-written text**: Say so briefly, offer a light polish or confirm it's ready as-is.
- **Mixed languages** (e.g., Spanglish): Match the dominant language; note the mix.
- **Sensitive content** (apologies, conflict): Preserve the emotional intent while elevating the tone.
- **Bullet lists / structured content**: Maintain the structure, rewrite each point.
