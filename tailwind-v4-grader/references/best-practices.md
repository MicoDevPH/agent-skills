# Tailwind CSS v4 Best Practices Reference

Use this document when you need detailed guidance on evaluating specific categories of Tailwind v4 usage.

---

## 1. Color System

### OKLCH is the standard
Tailwind v4 ships its entire default palette in OKLCH, not hex. OKLCH provides:
- **Perceptual uniformity**: A change of 0.1 in L (lightness) looks like the same brightness change regardless of hue. HSL does not do this.
- **Wide-gamut (P3) support**: Colors display more vibrantly on modern displays.
- **Predictable `color-mix()`**: Opacity modifiers and gradient interpolation behave more naturally.

### How to build color ramps
- Hold hue (H) and chroma (C) constant; vary lightness (L) in even steps.
- Taper chroma at the extremes (near white and near black, where gamut is narrower).
- Typical 50–950 scale uses L values: 0.97, 0.93, 0.86, 0.76, 0.63, 0.50, 0.42, 0.34, 0.26, 0.18, 0.10.

### `color-mix()` for tints and shades
```css
@theme {
  --color-brand: oklch(59% 0.24 255);
  --color-brand-100: color-mix(in oklch, var(--color-brand) 12%, white);
  --color-brand-500: var(--color-brand);
  --color-brand-900: color-mix(in oklch, var(--color-brand) 70%, black);
}
```

### What to flag
- Hardcoded hex values like `#3b82f6` or `rgb(...)` or `hsl(...)` in class strings or CSS
- Colors not defined as `--color-*` theme variables
- Inconsistent color ramps (e.g., `--color-primary` but no `--color-primary-100` through `--color-primary-900`)

---

## 2. Configuration & Setup

### CSS-first configuration
In v4, configuration moves from JavaScript into CSS using `@theme`:

```css
/* Entry CSS file */
@import "tailwindcss";

@theme {
  --color-brand: oklch(59% 0.24 255);
  --color-surface: oklch(98% 0 0);
  --breakpoint-xs: 30rem;
}
```

### Directive variants
| Directive | Behavior | Best For |
|---|---|---|
| `@theme` | Emits `var(--color-x)` reference in utilities; outputs CSS variable at `:root` | Default — allows overriding variables for dark mode, theming |
| `@theme inline` | Bakes the literal value into the utility instead of a `var()` reference | Values computed from other CSS variables |
| `@theme static` | Always generates ALL CSS variables in output, even unused ones | Design system packages; shared token libraries |
| `@theme reference` | Tokens available for configuration but NOT emitted as CSS variables | Reducing output size |

### What to look for
- Correct: `@import "tailwindcss"` in entry CSS
- Incorrect: `@tailwind base; @tailwind components; @tailwind utilities;`
- Incorrect: `tailwind.config.js` (use `@theme` in CSS instead)
- Migration crutch: `@config "../tailwind.config.js"` — acceptable temporarily but not ideal
- Missing: `postcss.config.js` and autoprefixer — no longer needed in v4

---

## 3. Component Extraction

### The fundamental principle
Extract components, NOT `@apply` classes.

### When to extract
| Signal | Action |
|---|---|
| Same class combo on 3+ elements | Extract to a framework component (React/Vue/Svelte) |
| Class string longer than ~12 utilities | Extract component OR split into nested elements |
| Complex state variants (disabled, loading, error) | Extract component with props |
| Design system element (Button, Card, Input) | Extract + document |

### `@apply` — the two acceptable cases
1. Styling third-party markup you cannot annotate (CMS-rendered content, vendor widgets)
2. Defining a single named utility group used by non-JSX templates

### Why avoid `@apply`
- Each `@apply` is a compile-time directive that duplicates CSS at build time
- Tailwind's JIT engine sees `@apply` as a black box and cannot tree-shake unused variants
- In a 100-component project, `@apply` abuse can bloat output by 40–60KB

### `@utility` as the alternative
For genuinely reusable patterns that can't be components, use `@utility`:

```css
@utility grid-fluid-* {
  display: grid;
  grid-template-columns: repeat(--value(integer), minmax(0, 1fr));
  gap: 1rem;
}
```

This registers a custom utility that participates in Tailwind's variant system (`hover:`, `md:`, `dark:`, etc.) and is tree-shakeable.

---

## 4. Class Organization

### Tooling
- **Install `prettier-plugin-tailwindcss`**: Auto-sorts classes in canonical order (layout, spacing, sizing, typography, visual, interactive states, responsive, dark mode). Makes diffs readable.
- **Use `cn()` from `tailwind-merge` or `clsx`**: Resolves conflicts and handles falsy values safely.

### Grouping pattern for long class lists
```tsx
className={cn(
  // Layout
  'flex flex-col',
  // Spacing
  'gap-4 p-6',
  // Typography
  'text-sm leading-relaxed',
  // Visual
  'rounded-lg border bg-card shadow-sm',
  // Interactive
  'transition-all hover:shadow-md',
  // Responsive
  'sm:flex-row sm:items-center',
  // Dark mode
  'dark:bg-card-dark dark:shadow-none',
  // Conditional
  isActive && 'border-primary ring-2 ring-primary/20',
)}
```

---

## 5. Responsive Design

### Container queries > viewport breakpoints
Container queries make components responsive based on their container's width, not the viewport:

```html
<div class="@container">
  <div class="flex flex-col @md:flex-row @md:items-center gap-4">
    <div class="h-12 w-12 shrink-0 rounded-lg bg-primary" />
    <div>
      <h3 class="text-lg font-semibold">Title</h3>
      <p class="text-sm text-muted-foreground">Description</p>
    </div>
  </div>
</div>
```

### Adaptive grids without multiple breakpoints
```html
<div class="grid grid-cols-[repeat(auto-fill,minmax(280px,1fr))] gap-4">
```

### Custom breakpoints in `@theme`
```css
@theme {
  --breakpoint-xs: 30rem;
  --breakpoint-sm: 40rem;
  --breakpoint-md: 48rem;
  --breakpoint-lg: 64rem;
  --breakpoint-xl: 80rem;
  --breakpoint-2xl: 96rem;
}
```

### Fluid typography
```css
font-size: clamp(1.875rem, 1.25rem + 2.5vw, 3.75rem);
```

---

## 6. Performance

### Dynamic classes — the #1 perf killer
Tailwind's scanner looks for complete, unbroken class name strings in source files.

```tsx
// WRONG — scanner cannot detect these
className={`bg-${color}-500`}

// CORRECT — complete class names are visible
const className = isDanger ? 'bg-red-500' : 'bg-blue-500';
```

### `@source` for external dependencies
```css
@source "../node_modules/@my-company/ui-lib";
@source inline(); /* For forcing dynamic class names into the bundle */
```

### Token set discipline
Every token in `@theme` generates utility classes. A `--color-*` value generates classes across `bg-`, `text-`, `border-`, `ring-`, `outline-`, `fill-`, `stroke-`, `from-`, `via-`, `to-`, `decoration-`, `accent-`, `caret-`, and `shadow-` families.

Rules of thumb:
- **Colors**: brand scale (3–5 steps), neutral scale (3–5 steps), semantic names (danger, success, warning)
- **Spacing**: override default scale only if the design uses a non-standard base unit
- **Typography**: one display font if needed; body font only if default stack is wrong
- **Radius**: card, button, input (three values cover most UIs)

### Minification
Tailwind v4 uses Lightning CSS natively. The CLI `--minify` flag is sufficient.

---

## 7. Dark Mode

### Three strategies
| Strategy | Implementation | Use Case |
|---|---|---|
| Media (default) | No config needed; `dark:` follows OS preference | Simple sites, no user toggle |
| Class-based | `@custom-variant dark (&:where(.dark, .dark *));` | App has a theme toggle |
| Data attribute | `@custom-variant dark (&:where([data-theme=dark], [data-theme=dark] *));` | Data-attribute-driven theming |

### Variable-override pattern (preferred)
Instead of sprinkling `dark:` on every element, override CSS variables in a `.dark` class:

```css
@theme {
  --color-surface: oklch(0.98 0 0);
  --color-ink: oklch(0.2 0 0);
}

.dark {
  --color-surface: oklch(0.12 0 0);
  --color-ink: oklch(0.92 0 0);
}
```

Because `@theme` emits `var(--color-surface)`, toggling `.dark` automatically flips every component.

### Flash prevention
```html
<script>
  document.documentElement.classList.toggle(
    "dark",
    localStorage.theme === "dark" ||
      (!("theme" in localStorage) &&
        window.matchMedia("(prefers-color-scheme: dark)").matches)
  );
</script>
```

### Native UI controls
Always set `scheme-dark` or `scheme-light` on `<html>` to match native scrollbars and form controls:
```html
<html class="dark scheme-dark">
```

---

## 8. v4 Migration

### Deprecated utilities cross-reference

| v3 | v4 |
|---|---|
| `shadow-sm` | `shadow-xs` |
| `shadow` | `shadow-sm` |
| `blur-sm` | `blur-xs` |
| `blur` | `blur-sm` |
| `rounded-sm` | `rounded-xs` |
| `outline-none` | `outline-hidden` |
| `overflow-ellipsis` | `text-ellipsis` |
| `flex-shrink-*` | `shrink-*` |
| `flex-grow-*` | `grow-*` |
| `order-none` | `order-0` |
| `bg-left-top` etc. | `bg-top-left` etc. |
| `break-words` | `wrap-break-word` |

### Removed utilities
- `bg-opacity-*`, `text-opacity-*`, `border-opacity-*`, `ring-opacity-*` — use opacity modifier syntax: `bg-black/50`
- `max-w-screen-*` — use container queries or custom values

### Plugin changes
- `@tailwindcss/container-queries` — built into core, no longer needed
- `@tailwindcss/aspect-ratio` — built into core, no longer needed
- JavaScript plugins — replaced by `@utility` and `@custom-variant` CSS directives

### Theme variable namespace changes
| v3 | v4 |
|---|---|
| `--font-size-*` | `--text-*` |
| `--font-family-*` | `--font-*` |
| `--letter-spacing-*` | `--tracking-*` |
| `--line-height-*` | `--leading-*` |
| `--transition-timing-function-*` | `--ease-*` |
| `--width-*` | `--container-*` |
| `--aspect-ratio-*` | `--aspect-*` |

### Other changes
- `theme()` function is deprecated — use `var(--color-*)` instead
- Default border color changed to `currentColor` (was `gray-200` in v3)
- Hover styles are ignored on mobile by default (no need for `hover: never` workaround)
- `@reference "tailwindcss"` for scoped Vue/Svelte/Astro `<style>` blocks
