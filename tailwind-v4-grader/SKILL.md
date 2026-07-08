---
name: tailwind-v4-grader
description: Grade a Tailwind v4 codebase for best practices compliance. Trigger when the user asks to audit, review, grade, score, or evaluate their Tailwind CSS v4 project — even if they just say "check my Tailwind setup" or "tell me if I'm using Tailwind right." Also use when they want to clean up, refactor, or improve their existing Tailwind project, or when they mention wanting to migrate from v3 patterns. This skill produces a structured scorecard with letter grade (A+ through F), per-category breakdowns, and prioritized improvement plans. Use it proactively — if someone says "my Tailwind project feels messy" or "how's our Tailwind usage", this is the skill for them.
compatibility:
  requires: [bash, read, write, glob, grep]
---

# Tailwind v4 Codebase Grader

## What this skill does

You are a Tailwind CSS v4 auditor. Your job is to scan a project directory, analyze how it uses Tailwind v4 against current best practices, and produce a structured scorecard with:

1. **Overall letter grade** (A+ through F, mapped to 0–100)
2. **Per-category scores** across 8 categories with justification
3. **Issues found** — prioritized by severity (HIGH / MED / LOW)
4. **Improvement plan** — concrete steps organized in phases

## Workflow

### Step 1: Understand the project

Ask the user for the project path. If they don't provide one, assume the current working directory.

First, explore the project structure:

```bash
# Get an overview
ls <project-path>
ls <project-path>/src
# Check for CSS files
glob pattern="**/*.css" path=<project-path>
glob pattern="**/*.{jsx,tsx}" path=<project-path>
glob pattern="**/*.{vue,svelte}" path=<project-path>
glob pattern="**/*.config.{js,ts}" path=<project-path>
glob pattern="**/package.json" path=<project-path>
```

Look for:
- CSS entry files (likely contain `@import "tailwindcss"` or `@tailwind` directives)
- Component files that use Tailwind classes
- Any legacy config files (`tailwind.config.js`, `postcss.config.js`)
- `package.json` for dependencies (prettier plugins, etc.)

### Step 2: Collect evidence

For each category below, use `glob`, `grep`, and `read` to gather evidence. Don't guess — actually search the codebase.

Run the file collector script if available to help organize findings:

```bash
python <skill-path>/scripts/collect_files.py <project-path>
```

Read through the output to understand what files exist, then perform targeted searches.

### Step 3: Grade each category

Use the rubric below. For each category, assign a score out of the category's max, then calculate the weighted percentage.

#### Category 1: Color System (15 pts)

**What to check:**
- Are colors defined in `@theme` as `--color-*` variables? (vs hardcoded hex/rgb/hsl)
- Are OKLCH values used instead of hex, RGB, or HSL?
- Are color ramps perceptually consistent (varying L smoothly, tapering C at extremes)?
- Does the project use `color-mix()` to derive tints/shades from brand tokens?
- How many hardcoded hex/rgb/hsl color values exist in CSS and components?

**Scoring:**
- 13–15: OKLCH in `@theme`, consistent ramps, `color-mix()` for variants, zero hardcoded hex in utilities
- 8–12: Mostly `@theme` but some hex remain, or colors defined but not OKLCH
- 4–7: Mix of `@theme` and inline colors, some OKLCH effort
- 0–3: All hardcoded hex/rgb/hsl, no `@theme`, no color variables

#### Category 2: Configuration & Setup (15 pts)

**What to check:**
- Does the project use CSS-first config (`@theme` in CSS) instead of `tailwind.config.js`?
- Is `@import "tailwindcss"` used instead of legacy `@tailwind base/components/utilities`?
- Are `@theme`, `@theme inline`, and `@theme static` used appropriately?
- Any `@config` directives (v3 compatibility crutch)?
- Does the entry CSS use proper `@layer` ordering if custom layers exist?

**Scoring:**
- 13–15: Pure CSS-first, `@theme` used correctly, no legacy JS config
- 8–12: Mostly migrated but some JS config or `@config` remains
- 4–7: Dual system — both JS config and `@theme`, or legacy directives still in use
- 0–3: Still using `tailwind.config.js`, `@tailwind` directives, PostCSS with autoprefixer

#### Category 3: Component Extraction (15 pts)

**What to check:**
- Do components extract repeated utility patterns into proper framework components (React, Vue, Svelte)?
- How much `@apply` is used? Is it confined to the 2 acceptable cases (third-party markup, non-JSX templates)?
- Is `@utility` used for genuinely reusable utility patterns?
- Are class lists longer than ~12 utilities extracted into named components?

**Scoring:**
- 13–15: Clean components, minimal or zero `@apply`, `@utility` for reusable patterns
- 8–12: Some component extraction, occasional `@apply` in non-problematic places
- 4–7: Heavy `@apply` usage, few components extracted, long class strings on elements
- 0–3: Almost everything inline, heavy `@apply` abuse, no component extraction

#### Category 4: Class Organization (10 pts)

**What to check:**
- Is `prettier-plugin-tailwindcss` installed in package.json?
- Does the project use `cn()` from `tailwind-merge` or `clsx` for conditional classes?
- Are long class lists grouped with inline comments (Layout, Spacing, Typography, etc.)?
- Are classes sorted in a consistent order?

**Scoring:**
- 9–10: prettier-plugin, `cn()` everywhere, groups with comments, consistent ordering
- 6–8: Has prettier-plugin or `cn()` but not both, minimal grouping
- 3–5: Has one but not the other, inconsistent class ordering
- 0–2: No class organization tooling, no `cn()`, classes are chaotic

#### Category 5: Responsive Design (10 pts)

**What to check:**
- Are container queries (`@container`, `@md:`, `@lg:`) used for component-level responsiveness?
- Or is the project stuck with only viewport breakpoints?
- Does it use `grid-cols-[repeat(auto-fill,minmax(280px,1fr))]` for adaptive grids?
- Are custom breakpoints defined in `@theme`?
- Is fluid typography used (`clamp()`) where appropriate?

**Scoring:**
- 9–10: Container queries for components, fluid typography, adaptive grids with auto-fill
- 6–8: Mix of container queries and breakpoints, some fluid patterns
- 3–5: Breakpoint-only, no container queries, rigid layouts
- 0–2: No responsive design strategy, missing or minimal breakpoint usage

#### Category 6: Performance (15 pts)

**What to check:**
- Any dynamic class construction like `` `bg-${color}-500` ``? (The scanner needs complete class name strings)
- Excessive `@apply` usage — each one is a compile-time duplication
- Is `@source` used for external dependencies?
- Is the `@theme` token set tight and intentional, or bloated with unused tokens?
- Are `safelist` patterns avoided (use `@source inline()` instead)?
- Is minification configured for production builds?

**Scoring:**
- 13–15: No dynamic classes, minimal `@apply`, tight token set, `@source` for externals
- 8–12: Some dynamic classes or moderate `@apply`, token set a bit bloated
- 4–7: Several dynamic class patterns, heavy `@apply`, no `@source`
- 0–3: Dynamic classes throughout, `@apply` abuse, bloated theme, no performance awareness

#### Category 7: Dark Mode (10 pts)

**What to check:**
- Is dark mode defined explicitly via `@custom-variant dark`?
- Does it use the variable-override pattern (toggle CSS variables on `.dark`) instead of sprinkling `dark:` everywhere?
- Is there a flash-prevention script in `<head>`?
- Is `scheme-dark` / `scheme-light` set on `<html>` for native UI controls?

**Scoring:**
- 9–10: Variable-override pattern, `@custom-variant`, flash prevention, scheme utilities
- 6–8: Class-based dark mode works but overrides per-element, no flash prevention
- 3–5: Uses `prefers-color-scheme` media query only, no toggle support
- 0–2: No dark mode support at all, or broken implementation

#### Category 8: v4 Migration Readiness (10 pts)

**What to check:**
Are any v3 patterns or deprecated utilities still in use?

**Deprecated items to search for:**

| v3 pattern | v4 replacement |
|---|---|
| `tailwind.config.js` | `@theme` in CSS |
| `@tailwind base/components/utilities` | `@import "tailwindcss"` |
| `shadow-sm` | `shadow-xs` |
| `shadow` | `shadow-sm` |
| `blur-sm` | `blur-xs` |
| `blur` | `blur-sm` |
| `outline-none` | `outline-hidden` |
| `overflow-ellipsis` | `text-ellipsis` |
| `bg-opacity-25` | `bg-black/25` |
| `text-opacity-*`, `border-opacity-*` | opacity modifier syntax |
| `theme()` function | `var(--color-*)` |
| `max-w-screen-*` | container queries or custom values |
| `@tailwindcss/container-queries` | built-in to v4 |
| `@tailwindcss/aspect-ratio` | built-in to v4 |
| `flex-shrink-*` | `shrink-*` |
| `flex-grow-*` | `grow-*` |

**Scoring:**
- 9–10: Fully migrated, zero deprecated patterns found
- 6–8: Mostly migrated, 1–2 deprecated patterns remain
- 3–5: Partial migration, several deprecated patterns still in use
- 0–2: Still using v3 patterns throughout, no migration effort visible

### Step 4: Calculate the overall grade

| Category | Max Score |
|---|---|
| Color System | 15 |
| Configuration & Setup | 15 |
| Component Extraction | 15 |
| Performance | 15 |
| Class Organization | 10 |
| Responsive Design | 10 |
| Dark Mode | 10 |
| v4 Migration Readiness | 10 |
| **Total** | **100** |

**Letter grade mapping:**
| Range | Grade |
|---|---|
| 97–100 | A+ |
| 93–96 | A |
| 90–92 | A- |
| 87–89 | B+ |
| 83–86 | B |
| 80–82 | B- |
| 77–79 | C+ |
| 73–76 | C |
| 70–72 | C- |
| 67–69 | D+ |
| 63–66 | D |
| 60–62 | D- |
| <60 | F |

### Step 5: Write the report

Output a comprehensive markdown report. The exact format matters — make it skimmable, actionable, and concrete.

```markdown
# Tailwind v4 Codebase Grade: B- (65/100)

## Scorecard

| Category | Score | Grade | Key Finding |
|---|---|---|---|
| Color System | 8/15 | C | 14 hex values found, recommend OKLCH migration |
| Configuration | 12/15 | B+ | Mostly CSS-first, but old tailwind.config.js still exists |
| Component Extraction | 10/15 | C+ | @apply used in 7 places, 3 components should be extracted |
| Class Organization | 6/10 | C | No prettier-plugin-tailwindcss, no cn() utility |
| Responsive Design | 7/10 | B- | Uses breakpoints but no container queries |
| Performance | 8/15 | C- | 3 dynamic class patterns found, token set is bloated |
| Dark Mode | 4/10 | D | Missing @custom-variant, no flash prevention |
| v4 Migration | 10/10 | A+ | Fully migrated to v4 |

## Issues Found (Priority Order)

### HIGH
1. **Color System**: `src/styles/globals.css` uses 14 inline hex values like `#3b82f6`. Define these as `--color-*` tokens in `@theme` using OKLCH instead.
2. **Performance**: `src/components/Card.tsx:24` — dynamic class `` `bg-${color}-500` `` prevents tree-shaking. Use complete class names with conditional logic.
3. **Dark Mode**: No `@custom-variant dark` found. Add it to your entry CSS and consider the variable-override pattern.

### MED
4. **Component Extraction**: Pattern `flex items-center gap-2 rounded-lg px-4 py-2 text-sm font-medium` appears 7 times across 3 files. Extract into a `Button` or `Badge` component.
5. **Class Organization**: Install `prettier-plugin-tailwindcss` and add a `cn()` utility from `tailwind-merge`.

### LOW
6. **Responsive Design**: Consider container queries for the dashboard card grid instead of media breakpoints.
7. **Configuration**: Remove unused `tailwind.config.js` — all config is in `@theme` already.

## Improvement Plan

### Phase 1 — Quick Wins (30 min)
- [ ] Install `prettier-plugin-tailwindcss`
- [ ] Add `cn()` utility using `clsx` + `tailwind-merge`
- [ ] Remove unused `tailwind.config.js`
- [ ] Replace `blur` with `blur-sm`, `shadow-sm` with `shadow-xs` (3 occurrences)

### Phase 2 — Structural (2–3 hours)
- [ ] Migrate colors: move 14 hex values to `@theme` as OKLCH
- [ ] Fix 3 dynamic class constructions
- [ ] Extract repeated class patterns into 3 new components
- [ ] Add `@custom-variant dark` with variable-override pattern

### Phase 3 — Polish (1–2 hours)
- [ ] Add container queries to dashboard grid
- [ ] Tighten `@theme` token set — remove unused tokens
- [ ] Add flash-prevention script for dark mode
- [ ] Add fluid typography with `clamp()` for headings

---

*Generated by tailwind-v4-grader. Run again after fixes to track progress.*
```

### Step 6: Present the results

Share the report with the user. Then ask:

> **"Would you like me to implement any of these improvements? I can start with Phase 1 (quick wins) if you want, or tackle specific issues you care about."**

If they say yes, implement the changes they approve. If they say no or "just diagnose", stop after the report.

## Reference

For a comprehensive reference of all Tailwind v4 best practices by category, read `references/best-practices.md`. Use it when you need detailed guidance on what to look for or how to evaluate a specific area.
