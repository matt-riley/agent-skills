# Animations

## Interruptible motion

Use CSS transitions for hover, toggle, press, and open/close: they retarget from the current state when the user changes their mind. Keyframes restart or snap, so keep them for sequences that run once.

## Transition only what changes

Name the properties: `transition-property: scale, background-color`, or `transition-[scale,background-color]` in Tailwind. Tailwind's `transition-all` animates everything, and bare `transition` covers a broad default set; avoid both. `transition-transform` covers `transform`, `translate`, `scale`, and `rotate`.

Add `will-change` only after seeing first-frame stutter (Safari benefits most), because each layer costs memory. Limit it to `transform`, `opacity`, `filter`, or `clip-path`. It does not help layout or paint properties such as `width`, `top`, `background`, or `border`.

## Enter

Split content into semantic groups (title, description, actions) instead of animating one container. Stagger groups by about 100ms; title words, if split, by about 80ms. Animate each from `opacity: 0`, `translateY(12px)`, and `blur(4px)` over about 300–400ms.

```tsx
const item = {
  hidden: { opacity: 0, y: 12, filter: "blur(4px)" },
  visible: { opacity: 1, y: 0, filter: "blur(0px)" },
};

<motion.div
  initial="hidden"
  animate="visible"
  variants={{ visible: { transition: { staggerChildren: 0.1 } } }}
>
  <motion.h1 variants={item}>Welcome</motion.h1>
  <motion.p variants={item}>Description</motion.p>
</motion.div>
```

Without Motion, use one keyframe animation with `animation-delay` steps of 100ms.

## Exit

Make exits shorter and quieter than enters, but keep a hint of direction. By default, animate to `opacity: 0`, `translateY(-12px)`, and `blur(4px)` over 150ms with `ease-in`. Slide fully out (`x: "-100%"`, 200ms) only when the destination matters, such as a closing drawer or a card returning to a list.

## Contextual icons

Animate icons that appear on hover or change with state, such as play/pause, like, or loading/success. Leave static navigation and decorative icons alone.

Use exactly these values:

- `scale`: `0.25` → `1`
- `opacity`: `0` → `1`
- `filter`: `blur(4px)` → `blur(0px)`
- `transition`: `{ type: "spring", duration: 0.3, bounce: 0 }`; in CSS, `300ms cubic-bezier(0.2, 0, 0, 1)`

If the project already has `motion` or `framer-motion`:

```tsx
<AnimatePresence initial={false} mode="popLayout">
  <motion.span
    key={isActive ? "active" : "inactive"}
    initial={{ opacity: 0, scale: 0.25, filter: "blur(4px)" }}
    animate={{ opacity: 1, scale: 1, filter: "blur(0px)" }}
    exit={{ opacity: 0, scale: 0.25, filter: "blur(4px)" }}
    transition={{ type: "spring", duration: 0.3, bounce: 0 }}
  >
    <Icon />
  </motion.span>
</AnimatePresence>
```

Otherwise keep both icons in the DOM and cross-fade them. The one in normal flow sets the size; the other overlays it.

```tsx
const icon =
  "transition-[opacity,filter,scale] duration-300 ease-[cubic-bezier(0.2,0,0,1)]";
const shown = "scale-100 opacity-100 blur-0";
const hidden = "scale-[0.25] opacity-0 blur-[4px]";

<span className="relative">
  <span className={cn(icon, "absolute inset-0 flex items-center justify-center", isActive ? shown : hidden)}>
    <ActiveIcon />
  </span>
  <span className={cn(icon, "block", isActive ? hidden : shown)}>
    <InactiveIcon />
  </span>
</span>;
```

## First render

`initial={false}` on `AnimatePresence` stops icon swaps, toggles, and tabs from animating on page load. Do not use it around a deliberate entrance, such as a staggered hero, because it skips the entrance. Check with a full page refresh.

## Press

Scale buttons to `0.96` on press, never below `0.95`, with a 150ms `ease-out` transition: `transition-transform duration-150 ease-out active:not-disabled:scale-[0.96]`, or `whileTap={{ scale: 0.96 }}` in Motion. Where the movement would distract, offer a `static` prop that omits the scale class.
