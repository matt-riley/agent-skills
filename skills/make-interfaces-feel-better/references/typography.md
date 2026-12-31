# Typography

## Text wrapping

| Text | Use | Tailwind |
| --- | --- | --- |
| Headings and titles | `text-wrap: balance` for even lines. Ignored beyond 6 lines in Chromium or 10 in Firefox | `text-balance` |
| Paragraphs, descriptions, captions, list items, card text | `text-wrap: pretty` to avoid a lone last word | `text-pretty` |
| Long text (10+ lines), code, preformatted text | Default wrapping, to avoid layout cost | None |

## Font smoothing

macOS renders text heavier than intended. Apply smoothing once at the root, never per element. Other platforms ignore it.

```css
html {
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
```

Tailwind: `antialiased` on `<html>`.

## Tabular numbers

Use `font-variant-numeric: tabular-nums` (Tailwind `tabular-nums`) for digits that change or align: counters, timers, updating prices, table columns, dashboards. Do not use it for static or decorative numbers, phone numbers, postcodes, or versions.

Some fonts, such as Inter, draw a wider, centred `1` in this mode. Check that it looks right.
