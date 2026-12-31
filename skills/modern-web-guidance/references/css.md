# CSS

"Guide `id`" means more detail from `npx -y modern-web-guidance@latest retrieve "<id>"`.

**Styling:** [Cascade](#cascade) · [Selectors and scoping](#selectors-and-scoping) · [Focus and touch](#focus-and-touch) · [Theming](#theming) · [Form controls and browser UI](#form-controls-and-browser-ui) · [Typography](#typography) · [Visual effects](#visual-effects) · [Transitions and animations](#transitions-and-animations) · [Generated content](#generated-content)

**Layout:** [Choosing a mode](#choosing-a-layout-mode) · [Flexbox](#flexbox) · [Grid and subgrid](#grid-and-subgrid) · [Container queries](#container-queries) · [Overlays and anchors](#overlays-and-anchor-positioning) · [Overflow](#overflow) · [Viewport units](#viewport-units) · [Masonry](#grid-lanes-masonry)

## Cascade

- Prefer `currentColor`, `inherit`, `em`, and container units over a new variable that repeats a value. On a child that animates with its parent, use `transition: inherit`.
- Use logical properties (`margin-inline-start`, `inline-size`) for anything that should flip in RTL, and physical ones for anything that should not. Translation tools flip pages even if the author never localizes.
- Declare layer order up front: `@layer reset, base, theme, components, utilities;`. Within a layer, wrap incidental filters and overridable defaults in `:where()`. Do not introduce BEM to manage specificity.
- Do not style `*`: web components and lower-priority layers cannot override it without `!important`. Reset specific elements instead.

## Selectors and scoping

- Style parents with `:has()` instead of JS classes: `label:has(:checked)`. You cannot nest `:has()` or put pseudo-elements inside it. Guides `child-state-based-styling`, `content-based-styling`.
- `details:nth-child(1 of [open])` matches the first open `<details>`; `details[open]:first-child` matches the first child only if it is open.
- Exclude with `:not()` instead of overriding later: `li:not(:last-child)`, `button:hover:not(:disabled)`. Overrides are fine for specialization, such as `button.primary`.
- An unsupported pseudo-class invalidates the whole selector list. Use the forgiving `:is()`/`:where()` rather than duplicate rules. This does not work for pseudo-elements.

  ```css
  [popover]:where(:popover-open, .\:popover-open) { /* native and polyfilled */ }
  ```

- Use `@scope` when proximity should win. `.card :not(.content *)` fails for nested cards; this does not:

  ```css
  @scope (.card) to (.content) { /* inside .card but not inside .content */ }
  ```

  It also fixes nested themes. `.dark .invert` and `.light .invert` have equal specificity, so the later rule always wins; with `@scope (.dark) { .invert { … } }` and `@scope (.light) { .invert { … } }` the closest ancestor wins.

## Focus and touch

- Style `:focus-visible`, not `:focus`. Never remove the outline without a visible replacement.
- Use `outline` with `outline-offset`. `box-shadow` rings disappear in forced colors and need an `outline` fallback there.
- Targets are at least 24×24 CSS pixels (WCAG 2.5.8 AA), larger under `@media (pointer: coarse)`. Set `min-block-size`/`min-inline-size` or padding, not a fixed size.
- `touch-action: none` blocks scrolling through the element. For custom gestures use `pan-y` (horizontal swipes) or `pan-x` (vertical swipes); keep `none` for cases like a drawing canvas.

## Theming

Put design values in custom properties on `:root`, in as few tiers as the project needs: literal (`--color-blue-10`), semantic (`--color-accent`), UI (`--surface-bg-subtle`), component (`--button-bg-primary-hover`). Follow existing naming first.

**Dark mode**

- `color-scheme: light dark` on `:root` follows the system; set `color-scheme` on a subtree to force one mode.
- `light-dark(a, b)` resolves from the element's `color-scheme`.
- **Trap:** on an inherited color property, `light-dark()` resolves first and children inherit the resolved color. A descendant with another `color-scheme` does not adapt. Pass such tokens as **unregistered** custom properties, and set `color` again where the scheme changes.
- Guides `dark-mode`, `component-specific-light-dark-theme`.

**Forced colors (Windows High Contrast)**

- The browser replaces author colors and strips `background-image`, `box-shadow`, and `border-image`. Do not rely on those for borders, separators, or state. Provide an `outline` or `border`, with system colors (`CanvasText`, `LinkText`, `ButtonText`, `Highlight`, `GrayText`) under `@media (forced-colors: active)`.
- Use `forced-color-adjust: none` only where the color is the information (swatches, syntax highlighting).

**Tints and interpolation**

- Prefer an existing token.
- Do not only change lightness, as in `oklab(from var(--primary) 0.9 a b)`: browsers do not yet gamut-map, so results are unpredictable. `color-mix(in oklab, var(--primary), white 30%)` stays in gamut but washes out. A mix of both is acceptable, up to 30%: `color-mix(in oklab, oklch(from var(--primary) 0.9 c h), white 30%)`.
- State the interpolation space for gradients and `color-mix()`. `in oklab` stays in gamut more easily but can wash out between opposite hues; `in oklch` keeps chroma but leaves gamut more easily. Avoid `in srgb` without a reason.
- Some pre-2024 browsers lack gradient color spaces. (`color-mix()` needs no such fallback.)

  ```css
  :root { --in-oklab: ; }
  @supports (linear-gradient(in oklab, white, black)) {
    :root { --in-oklab: in oklab; }
  }
  .card {
    /* The preamble ("to bottom") must not be empty without the variable. */
    background: linear-gradient(to bottom var(--in-oklab), var(--accent-color), var(--darker));
  }
  ```

## Form controls and browser UI

Before re-creating browser UI, check that CSS cannot style it enough: a replacement loses semantics, keyboard handling, IME, and assistive technology support.

- **Select:** use `<select>` with `appearance: base-select` on both the select and `::picker(select)`. It degrades to the native control. Guide `branded-select-styling`.

  ```css
  select, ::picker(select) { appearance: base-select; }
  ```

- **Inline choices:** checkbox or radio inside a `<label>`, styled with `label:has(:checked)`.
- **Checkbox, radio, switch:** `accent-color` for quick branding, or `appearance: none` plus `::before`/`::after`.
- **Text fields:** `field-sizing: content` sizes to content; `:placeholder-shown` and `::placeholder`; `resize: vertical` for `<textarea>`.
- **File input:** `::file-selector-button`. **Buttons:** `<button>`, not `<input type="submit">`.
- **Sliders:** `appearance: none`, plus `::-webkit-slider-thumb`/`::-moz-range-thumb` and `::-webkit-slider-runnable-track`/`::-moz-range-track`.
- **Validation:** `:user-invalid`/`:user-valid`, which match only after interaction, never `:invalid`/`:valid`.
- **Scrollbars:** `scrollbar-color` (thumb at least 3:1 against the track) and `scrollbar-width`. Do not hide scrollbars on scrollable regions. Guides `customize-scrollbar-color-and-thickness`, `adapt-scrollbar-to-contrast-preferences`.
- **Selection:** `::selection`. Do not put `user-select: none` on content; it breaks copying, translation, and "read from here".

## Typography

- Size in `rem` or `em`, not `px`. For fluid type, mix units inside `clamp()`: `clamp(2rem, 1rem + 5vw, 4rem)`. Never use `vw` alone.
- Use unitless `line-height`, and `overflow-wrap: break-word` or `anywhere` for long URLs.
- `text-wrap: balance` for headings; `text-wrap: pretty` for body text. Not on `*`: both cost performance. `balance` does not narrow the box, so avoid it on elements with a visible background or border.

## Visual effects

- `filter: drop-shadow()` follows transparent and irregular shapes; `box-shadow` does not.
- Limit `mix-blend-mode` with `isolation: isolate`.
- `corner-shape: squircle` is a progressive enhancement over `border-radius`.
- Gradient patterns: a second stop position of `0` snaps to the previous stop.

  ```css
  /* stripes */      background: linear-gradient(to right, var(--color-1) 50%, var(--color-2) 0) 0 / 2em;
  /* diagonal */     background: repeating-linear-gradient(-45deg, var(--color-1) 0 1em, var(--color-2) 0 2em);
  /* checkerboard */ background: repeating-conic-gradient(var(--color-1) 0 25%, var(--color-2) 0 50%) 0 / 2em 2em;
  /* pie */          background: conic-gradient(var(--color-1) var(--p), transparent 0%) var(--color-2);
  ```

- A chart drawn with gradients **must** have a semantic data table as an accessible alternative.

## Transitions and animations

- Animate `opacity` and `transform` (or `translate`, `scale`, `rotate`) to stay on the compositor.
- Animate to and from `display: none`, dialogs, and popovers with `transition-behavior: allow-discrete` plus `@starting-style`. Guide `animate-to-from-top-layer`.
- Use scroll-driven animations (`animation-timeline: scroll()`) for non-essential effects instead of scroll listeners, and View Transitions between layout states.
- For `content-visibility` and `contain`, see [performance.md](performance.md#rendering-and-containment).

**Reduced motion.** Do not globally set `animation-duration: 0.01ms`; some animations become *more* jarring. Give each animation its reduced version beside it:

```css
@property --animation-reduced {
  syntax: "*";
  inherits: false;
  initial-value: none;
}
@media (prefers-reduced-motion: reduce) {
  * { animation: var(--animation-reduced) !important; }
}
progress:not([value]) {
  animation: slide 1s infinite linear;
  --animation-reduced: slide 20s infinite linear;
}
```

## Generated content

- Do not put meaningful text in `content` (WCAG F87).
- Alt text syntax: `content: url(cloud.svg) / "Save";`. Use it only when the text is not already in the DOM: on a button labeled "Save" it reads "Save save".
- Silence decorative **text** with `content: "→" / "";`. Images are presentational already and need no empty alt. Describe an emoji only if your meaning differs from its official name.

## Choosing a layout mode

Stop at the first match; layouts can be nested.

1. One row or column → **flexbox**
2. Must align with a grandparent grid's tracks → **subgrid**
3. Rows and columns → **grid**
4. Prose in balanced columns → **multi-column**
5. Tightly packed items of varied height → see [masonry](#grid-lanes-masonry)
6. Floats, tethered to a trigger → **anchor positioning**

Prefer intrinsic sizes (`min-content`, `max-content`, `fit-content()`), `fr`, and `minmax()` over fixed sizes. Reserve media space with `aspect-ratio`. For `calc-size()`: guide `calculate-with-intrinsic-sizes`.

## Flexbox

- Items do not shrink below their content by default. Set `min-inline-size: 0` on items with long URLs or code.
- Use `safe` with positional alignment (`align-items: safe center`) so focusable content is not clipped when the container is too small.
- `justify-self` does nothing on flex items. Push an item to the end with `margin-inline-start: auto`.
- `flex-basis` overrides `width`; set only one, as in `flex: 1 1 250px`.
- `order` and `*-reverse` change visual order only; keyboard focus follows the DOM. Do not use them on interactive content.

## Grid and subgrid

Baseline status for Subgrid: Widely available. It's been Baseline since 2023-09-15.
Supported by: Chrome 117 (Sep 2023), Edge 117 (Sep 2023), Firefox 71 (Dec 2019), and Safari 16 (Sep 2022).

- `repeat(auto-fit, minmax(200px, 1fr))` stretches items to fill the row; `auto-fill` keeps empty tracks. Track size comes from `minmax()`, not the content, and the container needs a definite inline size.
- `justify-items`/`align-items` align content within tracks; `justify-content`/`align-content` align the tracks within the container.
- `grid-auto-flow: dense` reorders visually and breaks tab order; do not use it on interactive content.
- Use subgrid to align titles, metadata, and actions across cards. If the child count varies, use it on **one** axis, with `grid-auto-rows`/`-columns` on the other; otherwise extras pile into the last track.

```css
.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 1rem;
}
.card {
  grid-row: span 2;
  display: grid;
  grid-template-rows: auto 1fr;   /* fallback, overridden where subgrid is supported */
  grid-template-rows: subgrid;
}
```

## Container queries

Baseline status for Container queries: Widely available. It's been Baseline since 2023-02-14.
Supported by: Chrome 105 (Sep 2022), Edge 105 (Sep 2022), Firefox 110 (Feb 2023), and Safari 16 (Sep 2022).

Use container queries for components, media queries for page layout and user preferences.

```css
.card-wrapper { container: inline-size / card; }
@container card (inline-size > 400px) {
  .content { display: flex; gap: 2rem; }
}
.title { font-size: clamp(1rem, 4cqi, 2rem); }
```

- `container-type` is `inline-size` or `size`; `block-size` is not valid.
- The container is sized as if it had no children in the contained axis, so `size` needs a definite `block-size` or it collapses.
- `cqi`/`cqb` without a qualifying ancestor fall back to the small viewport.
- Guides `size-aware-styling`, `fluid-scaling`.

## Overlays and anchor positioning

Baseline status for <dialog>: Widely available. It's been Baseline since 2022-03-14.
Supported by: Chrome 37 (Aug 2014), Edge 79 (Jan 2020), Firefox 98 (Mar 2022), and Safari 15.4 (Mar 2022).
Baseline status for Popover: Newly available. It's been Baseline since 2025-01-27.
Supported by: Chrome 116 (Aug 2023), Edge 116 (Aug 2023), Firefox 125 (Apr 2024), Safari 17 (Sep 2023), and Safari iOS 18.3 (Jan 2025).
Core anchor positioning is supported by: Chrome 125, Edge 125, Firefox 147, and Safari 26. Sub-features such as `position-visibility` vary; older Safari lacks `@position-try`.

For dialog or popover, see [html.md](html.md#dialogs-and-popovers). Both use the top layer, so they need no `z-index`.

- Put `anchor-name` on the trigger and `position-anchor` on the overlay; place it with `position-area` or `anchor()`, size it with `anchor-size()`.
- `position-try-fallbacks: flip-block` (or `flip-inline`) repositions on overflow.
- Do not mix physical and logical keywords in one `position-area`.
- Feature-detect with `@supports (anchor-name: --x)` and provide an absolutely positioned fallback.
- Guides `position-aware-tooltips`, `resilient-context-menus-and-nested-dropdowns`, `anchor-positioning-tab-underline`.

## Overflow

Baseline status for scrollbar-gutter: Newly available. It's been Baseline since 2024-12-11.
Supported by: Chrome 94 (Sep 2021), Edge 94 (Sep 2021), Firefox 97 (Feb 2022), and Safari 18.2 (Dec 2024).
line-clamp is not natively supported by any major browser yet.

- `overflow: clip` clips without creating a scroll container; `hidden` creates one that scripts can scroll. Allow spill with `overflow-clip-margin`. Guide `overflow-clipping-control`.
- `scrollbar-gutter: stable` prevents a shift when the scrollbar appears. `overscroll-behavior: contain` stops scroll chaining to the page.
- For multi-line truncation, the prefixed set is specified and not deprecated:

  ```css
  .snippet {
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    line-clamp: 3;      /* ignored where unsupported */
    overflow: clip;
  }
  ```

## Viewport units

Baseline status for Small, large, and dynamic viewport units: Widely available. It's been Baseline since 2022-12-05.
Supported by: Chrome 108 (Nov 2022), Edge 108 (Dec 2022), Firefox 101 (May 2022), and Safari 15.4 (Mar 2022).

- Use `dvh` where mobile browser bars appear and disappear.
- `100vw` ignores the scrollbar and overflows horizontally. Use `100%`.

## Grid lanes (masonry)

Masonry is not natively supported by any major browser yet.

The spec is in development. The currently agreed-upon name is "grid lanes" (`display: grid-lanes`). Firefox ships `grid-template-rows: masonry` behind a flag; no other engines ship it in stable as of this writing.

Use multi-column, or `grid-auto-flow: dense` for non-interactive items, and enhance:

```css
.gallery     { columns: 3 200px; column-gap: 1rem; }
.gallery > * { break-inside: avoid; margin-block-end: 1rem; }

@supports (grid-template-rows: masonry) {
  .gallery {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    grid-template-rows: masonry;
    gap: 1rem;
    columns: unset;
  }
}
```
