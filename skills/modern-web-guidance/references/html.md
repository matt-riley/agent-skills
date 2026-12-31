# HTML

Landmarks, headings, names, and ARIA are in [accessibility.md](accessibility.md); image and video loading in [performance.md](performance.md); form fields in [forms.md](forms.md).

## Elements that get missed

- `<search>` wraps search and filter controls; no `role="search"` needed.
- `<button type="button">` for every non-submit button inside a form. `<a>` only for navigation.
- Never disable page zoom in the viewport meta tag.
- `<cite>` holds the **title** of a work, not the author. `<blockquote cite="url">` holds a machine-readable source; put the visible attribution in a `<figcaption>`.
- Use `<figure>` only for content with a caption or that is referenced as a unit.
- Code blocks are `<pre><code>`. If the block scrolls, add `tabindex="0"` to the `<pre>` so keyboard users can reach it.
- Boolean attributes take no value: `disabled`.
- Do not use `title` for tooltips.

## Dialogs and popovers

| Feature | Modality | Focus | Dismiss | Use for |
| :--- | :--- | :--- | :--- | :--- |
| `<dialog>` + `showModal()` | Modal | Contained; the rest of the page is inert | Esc, form, `closedby` | Decisions, settings |
| `popover` | Non-modal | Normal tab order | Click outside, Esc | Menus, tooltips, toasts |
| `<details>` | Inline | Normal tab order | Toggle summary | Accordions, FAQs |

- `closedby="any"` closes a dialog on backdrop click without JS.
- `<form method="dialog">` closes the dialog and puts the button's `value` in `dialog.returnValue`; read it in the `close` event. A single button can use `formmethod="dialog"`.
- `show()` is not modal. Do not call `showModal()` on an open popover; the two states exclude each other. `<dialog popover="auto">` is valid: dialog semantics with light dismiss.
- Style the page behind with `::backdrop`.
- Cross-browser fallbacks: `npx -y modern-web-guidance@latest retrieve "declarative-dialog-popover-control"`.

```html
<button popovertarget="help-menu">Info</button>
<div id="help-menu" popover="auto"><p>Standard help text.</p></div>

<dialog id="confirm" aria-labelledby="confirm-title">
  <form method="dialog">
    <h2 id="confirm-title">Confirm action?</h2>
    <button value="cancel">Cancel</button>
    <button value="confirm">Confirm</button>
  </form>
</dialog>
<script>
  const dialog = document.getElementById('confirm');
  dialog.addEventListener('close', () => console.log(dialog.returnValue));
  // dialog.showModal() from the trigger's click listener
</script>
```

## Details and summary

- Give several `<details>` the same `name` for an exclusive accordion.
- `<summary>` is the first child, and must not contain links or buttons.
- Style the open state with `details[open]` and the content with `details::details-content`.
- If you hide the marker, add another direction cue.
- Headings inside `<summary>` can lose their semantics. If the heading matters, use `<h2><button type="button" aria-expanded="false" aria-controls="section">…</button></h2>` instead.

## Inert and focus

- Put `inert` on background content while a custom overlay is open, or on off-screen menus. The overlay must not be inside the inert element. Dim it visually, for example `[inert] { opacity: 0.5; }`.
- `focus({ preventScroll: true })` can leave the focused element off-screen.

## Media

- Background video: `muted`, no `controls` attribute (so it is not focusable), `aria-hidden="true"`, and a separate way to pause it. Never hide focusable media from assistive technology.
- Add captions with `<track kind="captions" srclang="en" label="English">`.

## Dynamic styles

Pass state to CSS through custom properties, `el.style.setProperty('--brand-hue', hue)`, and keep the styling in the stylesheet. Use `addEventListener`, not inline handlers, which a strict CSP blocks.
