# Surfaces

## Concentric radius

For nested rounded elements, `outer radius = inner radius + padding`: a 12px inner radius with 8px padding needs a 20px outer radius. In Tailwind, `rounded-2xl p-2` around `rounded-lg` is 16 = 8 + 8. Above `24px` padding, treat the surfaces as separate and choose each radius independently.

## Optical alignment

- **Text and icon button:** `icon-side padding = text-side padding - 2px`, for example `pl-4 pr-3.5` with a trailing icon.
- **Play triangle:** shift it right by about `2px`.
- **Other uneven icons (stars, arrows, carets):** adjust the SVG `viewBox` or path. Use a margin such as `ml-px` only as a fallback.

## Shadows instead of borders

For buttons, cards, dropdowns, and modals whose border exists to show depth, prefer a transparent shadow; it adapts to any background. Keep borders for dividers, table cells, hairline separators, and form input outlines.

```css
:root {
  /* 1px ring, lift, ambient depth */
  --shadow-border:
    0px 0px 0px 1px rgba(0, 0, 0, 0.06), 0px 1px 2px -1px rgba(0, 0, 0, 0.06),
    0px 2px 4px 0px rgba(0, 0, 0, 0.04);
  --shadow-border-hover:
    0px 0px 0px 1px rgba(0, 0, 0, 0.08), 0px 1px 2px -1px rgba(0, 0, 0, 0.08),
    0px 2px 4px 0px rgba(0, 0, 0, 0.06);
}

/* Dark mode, using the project's own mechanism: a single ring, because depth shadows don't show */
.dark {
  --shadow-border: 0 0 0 1px rgba(255, 255, 255, 0.08);
  --shadow-border-hover: 0 0 0 1px rgba(255, 255, 255, 0.13);
}

.card {
  box-shadow: var(--shadow-border);
  transition: box-shadow 150ms ease-out;
}
.card:hover {
  box-shadow: var(--shadow-border-hover);
}
```

## Image outlines

Add an inset outline, which does not affect layout:

```css
img {
  outline: 1px solid rgba(0, 0, 0, 0.1); /* dark mode: rgba(255, 255, 255, 0.1) */
  outline-offset: -1px;
}
```

Tailwind: `outline outline-1 -outline-offset-1 outline-black/10 dark:outline-white/10`.

Use pure black or white only. Tinted neutrals (`slate`, `zinc`, `#111827`) pick up the surface colour and look like dirt on the edge. Never use the accent colour.

## Hit areas

Aim for 44×44px, and at least 40×40px. Extend smaller controls with a centred pseudo-element:

```tsx
<button className="relative size-5 after:absolute after:top-1/2 after:left-1/2 after:size-10 after:-translate-1/2">
  <CheckIcon />
</button>
```

Hit areas must never overlap. If they would, make the extension as large as possible without colliding.
