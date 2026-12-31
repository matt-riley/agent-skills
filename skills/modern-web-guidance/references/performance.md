# Performance

[LCP](#lcp-and-loading) · [INP](#inp) · [Rendering](#rendering-and-containment) · [Images](#images) · [Fonts](#fonts) · [Video](#video) · [Service workers](#service-workers) · [Code splitting](#code-splitting)

## LCP and loading

- Put the LCP image in the raw HTML as `<img fetchpriority="high">` so the preload scanner finds it. Never lazy-load it or render it with JS.
- For an LCP background image, preload it: `<link rel="preload" as="image" href="/images/bg-hero.webp" fetchpriority="high" type="image/webp">`.
- `fetchpriority="high"` is zero-sum: use it once or twice. Give `fetchpriority="low"` to large above-the-fold images that are not the LCP, such as later carousel slides.
- Inline critical CSS and defer the rest. Avoid `@import`; it creates request chains. A `media` attribute stops a non-matching stylesheet from blocking render.

  ```html
  <link rel="preload" href="non-critical.css" as="style" onload="this.onload=null;this.rel='stylesheet'">
  <noscript><link rel="stylesheet" href="non-critical.css"></noscript>
  ```

- `type="module"` scripts are deferred already. Use `async` only for independent scripts.
- Load third-party scripts with `defer` and late in the page. Self-host critical ones to save a connection and control caching.

| Hint | Use for |
| :--- | :--- |
| `preconnect` | Essential third-party origins (API, fonts) |
| `dns-prefetch` | Less critical origins |
| `preload` | Assets needed now for this page |
| `prefetch` | Assets for the next navigation |

## INP

| Task length | Action |
| :--- | :--- |
| Under 50ms | Run synchronously |
| 50-250ms | Slice, and yield with `scheduler.yield()` |
| Over 250ms | Move to a Web Worker |

`scheduler.yield()` puts the continuation at the *front* of the queue; `setTimeout(…, 0)` puts it at the back, so use that only as the fallback.

```javascript
async function yieldToMain() {
  if ('scheduler' in window && 'yield' in scheduler) {
    return await scheduler.yield();
  }
  return new Promise(resolve => setTimeout(resolve, 0));
}

async function processLargeList(items) {
  for (let i = 0; i < items.length; i++) {
    processItem(items[i]);
    if (i % 50 === 0) await yieldToMain();
  }
}
```

- Update the UI first, then do the heavy work.
- Batch DOM reads (`offsetHeight`, `getBoundingClientRect`), then writes. Interleaving them forces layout each time.
- Debounce or throttle `scroll`, `resize`, and fast `input` handlers.

## Rendering and containment

- On large pages, use `content-visibility: auto` for off-screen sections, always with `contain-intrinsic-size` to prevent scrollbar jumps. Skip it above the fold and on small pages.
- Give the placeholder the `auto` keyword and a size derived from the content, in `lh` or `rem`. For uneven items, use an average.

  ```css
  .row {
    content-visibility: auto;
    /* title + gap + description */
    contain-intrinsic-block-size: auto calc(1lh + .4rem + .85lh);
  }
  ```

- `content-visibility: auto` keeps skipped content in the accessibility tree.
- `contain: layout style paint` isolates widgets.
- Apply `will-change` narrowly, for example on `:hover`. Broad use wastes GPU memory.

## Images

- Offer AVIF, then WebP, then JPEG/PNG through `<picture>`. Add `media` and per-source `width`/`height` for art direction.
- `srcset` with `w` descriptors needs `sizes`; without it the browser assumes `100vw`.
- Set `width` and `height` so the browser reserves space. Use `loading="lazy"` on below-the-fold images and iframes only.

```html
<picture>
  <source type="image/avif" srcset="hero-400w.avif 400w, hero-800w.avif 800w" sizes="(max-width: 600px) 100vw, 50vw">
  <source type="image/webp" srcset="hero-400w.webp 400w, hero-800w.webp 800w" sizes="(max-width: 600px) 100vw, 50vw">
  <img src="hero-800w.jpg" alt="Descriptive text" width="800" height="600" fetchpriority="high">
</picture>
```

## Fonts

- Preload only fonts used above the fold. `crossorigin` is required **even for the same origin**, or the font downloads twice.

  ```html
  <link rel="preload" href="/fonts/modern-sans.woff2" as="font" type="font/woff2" crossorigin>
  ```

- Subset fonts to the weights and characters in use.

## Video

- Set `width`, `height`, and `poster`. Offer WebM before MP4.
- Use `preload="none"` for non-critical video, and `loading="lazy"` for off-screen video, which also defers the poster.
- Do not autoplay large files.

## Service workers

| Content | Workbox strategy |
| :--- | :--- |
| Hashed static assets (JS, CSS, fonts) | `CacheFirst` with `ExpirationPlugin` |
| API data that may be slightly stale | `StaleWhileRevalidate` |
| HTML navigations | `NetworkFirst` |

- Opaque responses (status 0, cross-origin without CORS) use a lot of quota and hide failures. Never accept them in `CacheFirst`; use `new CacheableResponsePlugin({ statuses: [200] })` there. Only `NetworkFirst` and `StaleWhileRevalidate` may cache them.
- Only GET requests can be cached. Queue offline submissions with background sync.
- Without hashed or versioned asset names, users stay on stale files.

## Code splitting

Split routes and heavy libraries with `import()`, and separate vendor chunks in the bundler:

```javascript
button.addEventListener('click', async () => {
  const { heavyFunction } = await import('./heavy-module.js');
  heavyFunction();
});
```
