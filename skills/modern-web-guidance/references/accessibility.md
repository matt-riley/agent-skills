# Accessibility

Conformance is the floor, not the goal, and no checklist replaces testing with assistive technology and disabled users.

[Structure](#structure) · [ARIA](#aria) · [Names](#names-and-descriptions) · [Visually hidden](#visually-hidden) · [Page metadata](#page-metadata) · [Keyboard and focus](#keyboard-and-focus) · [Images and media](#images-and-media) · [Forms](#forms) · [Live regions](#live-regions) · [Contrast and text](#contrast-and-text) · [Motion](#motion) · [Dialogs](#dialogs) · [Testing](#testing)

## Structure

- Put all content in landmarks, but do not overuse them. A labeled `<section>` becomes a `region` landmark; use it as a last resort.
- Do not skip heading levels, and do not style a `<div>` as a heading.
- Do not place headings inside `<summary>`: they can vanish from heading lists. Headings inside closed `<details>` cannot be reached by heading navigation. Use a button inside a heading ([html.md](html.md#details-and-summary)).
- Put a skip link before repeated navigation and before long or infinite lists. Its target must be focusable: `<main id="content" tabindex="-1">`.
- Data tables need `<caption>` and `<th scope="col">` or `scope="row"`. Do not use tables for layout.

## ARIA

- Native elements first. Do not add redundant roles or properties (`<nav role="navigation">`, `required` with `aria-required`).
- **Exception:** Safari drops list semantics from `<ul>`/`<ol>` outside `<nav>` with `list-style: none` or `display: flex`/`grid`. Restore them with `role="list"`.
- A role is a promise: `role="tab"` needs tab keyboard behavior.
- `disabled` removes an element from the focus order, and `tabindex="0"` does not bring it back. `aria-disabled="true"` keeps it discoverable, which often suits toolbar buttons, but you must block the action yourself.
- Custom elements can set semantics through `ElementInternals`, which markup and some test tools do not show. Check the accessibility tree.

## Names and descriptions

- Prefer native naming: `<label>`, `<caption>`, `<legend>`, `<figcaption>`. Use `for`/`id` even when the input is nested in the label.
- Prefer `aria-labelledby` over `aria-label` when visible text exists; it also translates better.
- Do not name elements without a role, such as plain `<div>` or `<span>`.
- Same `href`, same name; different `href`, different name. Tell repeated controls apart with hidden text ("Edit *billing address*").
- Keep out of the name: the role ("Primary navigation" in a `<nav>`), state already in ARIA (`aria-expanded`, `aria-checked`), errors, and instructions. Put those last two in `aria-describedby`.
- `title` and `placeholder` are not names.

## Visually hidden

For screen-reader-only text: skip links, icon buttons, extra context.

```css
/* :focus-within / :active let skip links and other focusable content appear. */
.visually-hidden:where(:not(:focus-within, :active)) {
  position: absolute !important;
  clip-path: inset(50%) !important;
  overflow: hidden !important;
  width: 1px !important;
  height: 1px !important;
  margin: -1px !important;
  padding: 0 !important;
  border: 0 !important;
  white-space: nowrap !important;
}
```

Style the visible state separately; give a skip link fixed positioning at the top so the page does not shift.

| Intent | Visual | Screen reader | Focusable | Pattern |
| :--- | :--- | :--- | :--- | :--- |
| Screen reader only | No | Yes | If interactive | `.visually-hidden` |
| Visual only | Yes | No | **Must not be** | `aria-hidden="true"` |
| Hidden for all | No | No | No | `hidden` / `display: none` |

Never put `aria-hidden="true"` or `role="presentation"` on a focusable element or its ancestors.

## Page metadata

- Set `<html lang>`, and `lang` on passages in another language.
- Put the unique part of `<title>` first. In an SPA, update the title and move focus on navigation.
- Give every `<iframe>` a `title`. Do not disable its scrolling; users who zoom need it.

## Keyboard and focus

- DOM order is tab order. No positive `tabindex`; `0` adds an element to the order, `-1` allows focus by script only. Anything focusable needs a role.
- For a custom button-like widget, act on Enter at `keydown` and on Space at `keyup`, and call `preventDefault()` for Space at `keydown` to stop scrolling. This matches native `<button>`; use the real element when you can.
- Expose toggles with `aria-expanded` or `aria-pressed`.
- Focus ring styling is in [css.md](css.md#focus-and-touch).

## Images and media

- Describe the purpose: "Search", not "Magnifying glass", and no "Image of…". Decorative images take `alt=""`; decorative SVGs `aria-hidden="true"`.
- Informative inline SVG: `role="img"` with a nested `<title>`.
- Charts and infographics: a caption or `aria-describedby`, and preferably a data table.
- Captions for video. A transcript for audio: `<audio aria-details="transcript">` pointing at a `<details id="transcript">`.

## Forms

Field, label, and validation patterns are in [forms.md](forms.md).

- Put hints above the input and link them with `aria-describedby`; autocomplete popups cover what is below.
- Do not submit or navigate on focus change alone.

## Live regions

| Urgency | `aria-live` | Effect | Example |
| :--- | :--- | :--- | :--- |
| Critical | `assertive` (or `role="alert"`) | Interrupts, clears the speech queue | Session timeout, data loss |
| Standard | `polite` | At the next pause | Search results, "Saved" |
| Passive | `off` | Only when navigated to | Live character count |

- Keep one `polite` and one `assertive` region per page for non-visible announcements, or use the framework's announcer.
- Debounce fast updates such as a combobox result count. Delay slightly while the user types or focus moves, so speech does not collide.
- Do not announce "Loading…" unless it is really informative.
- Updates inside DOM that has become `inert` (behind a modal) may never be announced.

## Contrast and text

- Text 4.5:1; large text and icons 3:1; component boundaries and states (input borders, checkmarks, switch thumbs) 3:1.
- Never show state or errors by color alone; add an icon or text.
- Text must resize to 200% without loss. Size in `rem`/`em`. Keep lines to about `80ch`. Use `text-align: start`, never `justify`.
- Emphasize with `<em>`/`<strong>` or bold, sparingly, not with all caps.
- Support dark mode together with `color-scheme` ([css.md](css.md#theming)). Use `@media (prefers-contrast: more)` only to strengthen low-contrast accents.

## Motion

- Honor `prefers-reduced-motion` ([css.md](css.md#transitions-and-animations)).
- Provide a pause control for carousels and other persistent motion.
- Never flash more than three times per second; it can cause seizures.

## Dialogs

- `<dialog>` with `showModal()` makes the rest of the page inert. Do **not** add a focus trap.
- Name it with `aria-labelledby`.
- If you cannot use `<dialog>`, set `inert` on everything outside the overlay ([html.md](html.md#inert-and-focus)).

## Testing

- Run axe-core or Lighthouse, but a 100% score does not prove usability.
- Use the keyboard alone: everything reachable and operable, focus never stuck.
- Test common pairs: JAWS + Chrome, NVDA + Firefox, Narrator + Edge, VoiceOver + Safari (macOS and iOS), TalkBack + Chrome.
