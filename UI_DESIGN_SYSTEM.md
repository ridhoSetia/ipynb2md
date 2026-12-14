<!-- Design System for ipynb2md | Self-Hosted Notebook & PDF to AI-Friendly Markdown Converter -->

# Design System: ipynb2md

## 0. Brand Context

**ipynb2md** is a self-hosted homelab web application and REST API built to convert Jupyter Notebook (`.ipynb`) and PDF (`.pdf`) files into clean, token-efficient Markdown for AI assistants and LLMs. The platform serves developers, data scientists, researchers, and homelab users seeking fast, private, and reliable document-to-Markdown conversion.

The brand persona is structured across four primary observable qualities:
- **Editorial Authority** (neutral base `#333333` body text and bold weight 700 headings project technical clarity and reliability)
- **High Action Energy** (vibrant crimson red `#e63946` accents and warm amber `#f7a71a` highlights draw immediate focus to primary conversion actions and metrics)
- **Grounded Modernity** (humanist sans-serif `PT Sans` paired with rounded 18px containers softens dense technical controls and Markdown output)
- **Transparency and Simplicity** (crisp white canvas `#ffffff` with subtle `#ededed` section delineation keeps the conversion workflow clean and distraction-free)

Sources:
- `app/static/index.html`
- `app/static/style.css`
- `app/static/app.js`

## 1. Visual Theme & Atmosphere

The **ipynb2md** interface balances clean technical precision with warm visual accessibility, anchored by neutral structural tones and bold crimson action points. Rather than relying on sterile grays or dark-only developer clichés, **ipynb2md** combines crisp `#ffffff` surfaces with saturated crimson reds and warm golds for high-clarity interactive cues.

The canvas presents an airy layout dominated by pristine `#ffffff` surfaces paired with deep `#333333` text and `#444444` supporting copy. Strategic contrast points emerge through high-visibility crimson `#e63946` buttons and active indicators, keeping primary actions unmistakable. Generous breathing room with standard `20px` component gaps and structured spacing guarantees comfortable reading across all screen widths.

Typography is anchored by `PT Sans`, deployed with disciplined rhythmic proportionality. Headings leverage weight `700` with snug line heights (`1.2` to `1.25` ratio), conveying decisiveness without visual clutter. Body copy remains at `16px` weight `400` with a `24px` line height (`1.5` ratio), ensuring options, hints, and documentation remain effortless to digest.

A distinctive micro-technique is the pill-shaped interaction token: high-priority CTA buttons utilize a `50px` border-radius with crimson `#e63946` fills and white `#ffffff` text, while control panels and output cards feature generous `18px` rounded corners. Elevation is restrained; instead of floating shadows, **ipynb2md** relies on clean `1px` borders in `#ededed` and sharp tonal shifts to construct visual hierarchy.

**Design Principles:**
- **High-Visibility Action Accents**: Crimson `#e63946` and bright red `#fa0101` are strictly reserved for primary actions (`Download .md`), active drop-zone states, and urgent highlights.
- **Rhythmic Modular Spacing**: Layout adheres to a strict `4px` base increment, with `20px` and `24px` serving as standard padding and `52px` to `100px` separating major sections.
- **Contained Card Architecture**: Control panels, upload drop-zones, and output containers sit within `18px` rounded enclosures.
- **Elevation through Separation**: Layering relies on crisp `#ededed` hairlines and high-contrast `#333333` / `#1f2124` surfaces rather than diffusive drop shadows.

**Key Characteristics:**
- Primary brand accent -- vivid crimson `#e63946` for primary CTAs and active highlights
- Baseline typography -- clean humanist `PT Sans` spanning `12px` to `48px`
- Body text standard -- `#333333` at `16px` with `24px` line height for optimal readability
- Heavyweight headings -- weight `700` with proportional leading between `1.2` and `1.25`
- Action element geometry -- prominent pill buttons with full `50px` border radius
- Structural card rounding -- consistent `18px` border radius on panels and containers
- Border framing -- neutral `#ededed` `1px` dividers for low-noise structure
- Minimalist shadow footprint -- subtle elevation using `rgba(0, 0, 0, 0.5) 0px 0px 10px 0px` only for overlays
- Secondary energy tokens -- warm gold `#f7a71a` and solar yellow `#fbcc2f` for metric/status highlights
- Dark structural foundation -- dark charcoal `#1f2124` and solid `#000000` for high-contrast boundaries

## 2. Color Palette & Roles

The palette is bifurcated into a high-utility neutral structural spectrum and a dynamic family of crimson and amber accents.

### Brand Accents

| Role | Token / Hex | Layer | Usage Context |
|---|---|---|---|
| Primary Brand Red | `#e63946` | L1 Infrastructure | Primary CTA buttons (`Download .md`), active drop-zone, focus highlights |
| Dark Crimson | `#bb1717` | L1 Infrastructure | Hover states on crimson CTAs, pressed indicators |
| Bright Energy Red | `#fa0101` | L1 Infrastructure | Error accents, alert callouts, focus outlines |
| Vivid Red | `#cf2e2e` | L2 System | Editorial highlights, secondary emphasis |
| Deep Red | `#e00020` | L4 Content | Featured badge or banner accent |
| Warm Gold | `#f7a71a` | L1 Infrastructure | Token/page metric highlights, status markers |
| Solar Yellow | `#fbcc2f` | L2 System | Secondary alert badges, format tags |
| Safety Orange-Red | `#f04020` | L4 Content | Warning icons, specialized status marks |

### Structural Neutrals

| Role | Token / Hex | Layer | Usage Context |
|---|---|---|---|
| Primary Text & Line | `#333333` | L1 Infrastructure | Primary headings, body copy, default border outlines |
| Pure Canvas White | `#ffffff` | L1 Infrastructure | Page background, card surfaces, button text on crimson |
| Secondary Text | `#444444` | L1 Infrastructure | Subtitles, option descriptions, metadata labels |
| True Black | `#000000` | L1 Infrastructure | Deep shadows, high-contrast borders |
| Muted Gray | `#727272` | L1 Infrastructure | Form placeholders, helper text, disabled text |
| Divider Gray | `#ededed` | L1 Infrastructure | Card borders, horizontal rules, inset surfaces |
| Slate Border | `#bec5d6` | L2 System | Form field outlines, subtle button borders |
| Medium Overlay Gray | `#a5a5a5` | L3 Campaign | Disabled button fills, translucent scrims |
| Charcoal Foundation | `#1f2124` | L1 Infrastructure | High-contrast code/output or dark-surface containers |
| Cyan Bluish Gray | `#abb8c3` | L2 System | Secondary preset borders |

### CSS Variables

```css
:root {
  --brand-red: #e63946;
  --brand-red-hover: #bb1717;
  --brand-red-bright: #fa0101;
  --brand-gold: #f7a71a;
  --brand-yellow: #fbcc2f;
  --text-primary: #333333;
  --text-secondary: #444444;
  --text-muted: #727272;
  --bg-canvas: #ffffff;
  --bg-charcoal: #1f2124;
  --border-divider: #ededed;
  --border-slate: #bec5d6;
  --disabled-bg: #a5a5a5;
}
```

## 3. Typography Rules

Typography on **ipynb2md** is powered by `PT Sans` (loaded via Google Fonts in weights `400` and `700`, normal & italic), plus monospace (`ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace`) for Markdown output and inline code tokens. All weights are strictly numeric.

### Type Hierarchy Table

| Role | Font Family | Size | Weight | Line Height | Tracking | Text Transform |
|---|---|---|---|---|---|---|
| Display Hero | `Helvetica` | `48px` | `700` | `57.6px` | normal | none |
| Page Title H1 | `Helvetica` | `40px` | `700` | `48px` | normal | none |
| Section Title H2 | `Helvetica` | `36px` | `700` | `43.2px` | normal | none |
| Card Title H3 | `Helvetica` | `24px` | `700` | `28.8px` | normal | none |
| Card Subtitle H4 | `Helvetica` | `20px` | `700` | `24px` | normal | none |
| Nav / Lead | `Helvetica` | `18px` | `600` | `25.2px` | normal | none |
| Body Regular | `Helvetica` | `16px` | `400` | `24px` | normal | none |
| Body Bold | `Helvetica` | `16px` | `700` | `24px` | normal | capitalize |
| Button Action | `Helvetica` | `16px` | `500` | `16px` | normal | capitalize |
| UI Label | `Roboto` / `Helvetica` | `16px` | `600` | `26px` | normal | none |
| Caption Regular | `Helvetica` | `14px` | `400` | `18.2px` | normal | none |
| Caption Medium | `Helvetica` | `14px` | `500` | `14px` | normal | none |
| Overline Label | `Helvetica` | `12px` | `700` | `17.28px` | normal | capitalize |
| Metadata / Stat Tag | `Helvetica` | `12px` | `500` | `12px` | normal | none |

### Typography Strategies

- **Strict Weight Pairings**: Headings consistently use weight `700`. Interactive elements leverage weight `500`. Body paragraphs strictly deploy weight `400`.
- **Proportional Leading**: Major headings utilize a `1.2` ratio (`57.6px` line-height for `48px` font size), preventing multiline title collisions. Standard body text maintains a comfortable `1.5` ratio (`24px` line-height for `16px` font size).
- **Monospace Output Clarity**: Converted Markdown previews and inline `<code>` tags use a crisp monospace stack at `14px` (`line-height: 1.55`) for effortless inspection.

## 4. Component Stylings

### Buttons

#### Primary Pill Button (CTA — `Download .md`)
- Background: `#e63946`
- Text Color: `#ffffff`
- Typography: `Helvetica`, `16px`, weight `500`, line-height `16px`
- Border: none
- Border Radius: `50px`
- Padding: `12px 24px` (standard touch target >= `44px`)
- Transition: `0.3s ease`
- Hover state: Background shifts toward dark crimson `#bb1717`
- Active state: Scale down `0.98`, background `#bb1717`
- Disabled state: Background `#a5a5a5`, text `#ffffff`, `cursor: not-allowed`

#### Secondary Pill / Outline Button (`Copy Markdown`)
- Background: `#ffffff`
- Text Color: `#333333`
- Typography: `Helvetica`, `16px`, weight `500`, line-height `16px`
- Border: `1px solid #bec5d6`
- Border Radius: `50px`
- Padding: `12px 24px`
- Transition: `0.3s ease`
- Hover state: Border color `#e63946`, text color `#e63946`

#### Ghost Header Button
- Background: transparent (`rgba(0, 0, 0, 0)`)
- Text Color: `#333333`
- Typography: `Helvetica`, `16px`, weight `400`, line-height `24px`
- Border Radius: `3px`
- Padding: `8px 16px`
- Transition: `0.3s ease`
- Hover state: Text color `#e63946`

### Cards & Containers

#### Control & Output Cards (`.panel`)
- Background: `#ffffff`
- Border: `1px solid #ededed`
- Border Radius: `18px`
- Overflow: hidden
- Padding: `20px`
- Hover / Interactive highlight: Border color `#bec5d6`

#### Upload Drop-Zone (`.drop-zone`)
- Background: `#ffffff`
- Border: `2px dashed #bec5d6`
- Border Radius: `18px`
- Padding: `24px 20px`
- Hover / Drag-Over: Border color `#e63946`, subtle crimson tint `rgba(230, 57, 70, 0.04)`

#### Metric / Stat Pill
- Background: `#ffffff`
- Border: `1px solid #ededed`
- Border Radius: `50px`
- Padding: `6px 12px`
- Value Display: weight `700` in `#e63946` (or `#333333`)
- Label Text: `12px`–`14px` weight `500` in `#727272`

### Navigation & Header

#### Global Top Bar
- Height: `72px`
- Background: `#ffffff` with bottom border `1px solid #ededed`
- Brand Logo: Left-aligned, bold `Helvetica` weight `700` (`ipynb` in `#333333`, `2md` in `#e63946`)

## 5. Layout Principles

**ipynb2md** employs a `4px` modular spacing grid with generous desktop margins and clean single-column stacking on mobile devices.

### Spacing Scale

| Token | Dimension | Common Use Case |
|---|---|---|
| `space-1` | `4px` | Fine alignment offsets, icon-to-text micro spacing |
| `space-2` | `8px` | Button inline gaps, badge internal padding |
| `space-3` | `12px` | Compact form padding, secondary list item gaps |
| `space-4` | `16px` | Card internal padding, grid gutters on mobile |
| `space-5` | `20px` | Standard component gap, primary card padding |
| `space-6` | `24px` | Feature tile padding, container lateral margins |
| `space-10` | `40px` | Sub-section spacing, desktop grid gutters |
| `space-13` | `52px` | Intermediate content block separation |
| `space-18` | `72px` | Header height |

### Grid and Breakpoints

- Max Content Width: `1200px` (centered with auto margins)
- Container Padding: `24px` on desktop, `16px` on mobile
- Main Workbench Grid: `360px 1fr` on desktop (`>= 768px`), single-column stack on mobile/tablet (`<= 767px`)

## 6. Depth & Elevation

**ipynb2md** is intentionally a flat, structural design system. The user experience prioritizes crisp document readability and precision over artificial floating layers.

### Elevation Table

| Level | Value | Primary Use Case |
|---|---|---|
| Flat / None | `none` | Primary surface panels, drop-zone, stat pills, Markdown editor |
| Ambient Elevation | `rgba(0, 0, 0, 0.5) 0px 0px 10px 0px` | Modal overlays, floating dropdown menus (if added) |

### Surface Separation Philosophy
Rather than stacking shadow tiers, **ipynb2md** establishes hierarchy through:
- Color Contrast: Clean `#ffffff` canvas paired with `#333333` text and `#e63946` primary actions
- Hairline Boundaries: `1px` borders using `#ededed` or `#bec5d6` to isolate interactive cards
- Edge Geometry: `18px` rounded cards paired with `50px` pill buttons

## 6.5. Motion System

Motion on **ipynb2md** serves an informative, communicative function, providing subtle feedback during file drag-and-drop and button interactions.

### Motion Tokens

| Tier | Duration | Easing | Usage Context |
|---|---|---|---|
| Fast Feedback | `0.3s` (`300ms`) | `ease` | Button color shifts, border transitions, link hover |
| State Transition | `0.5s` (`500ms`) | `ease-in-out` | Panel reveals, option group toggles |

### Reduced Motion Support
```css
@media (prefers-reduced-motion: reduce) {
  * {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

## 7. Content & Voice

### Editorial Tone
The editorial tone is clear, direct, and technical. Labels communicate exactly how each conversion option optimizes Markdown output for AI reading.

- **Direct and Functional**: Concise labels such as `"Strip base64 images"`, `"Embed images in Markdown"`, `"Include page markers"`, `"Copy Markdown"`, and `"Download .md"`.
- **No Decorative Clutter**: Keep copy scannable and focused on notebook/PDF conversion workflows.

### Capitalization and Syntax
- Action Labels: Title Case (`"Copy Markdown"`, `"Download .md"`)
- Section Headers: Clear uppercase or Title Case (`"AI Optimization Options"`)

## 8. Do's and Don'ts

### Do's
- DO use `#333333` as the primary body text color on `#ffffff` backgrounds for balanced contrast.
- DO employ `#e63946` exclusively for primary action triggers (`Download .md`), brand accents, and active drop-zone indicators.
- DO round major panels and drop-zones with an `18px` border radius.
- DO format primary call-to-action buttons as pills with a `50px` border radius.
- DO maintain a `4px` modular spacing rhythm (favoring `16px`, `20px`, `24px`, `52px`).
- DO use numeric font weights (`400`, `500`, `600`, `700`) in all style declarations.

### Don'ts
- DON'T use pure black `#000000` for long-form body copy; use `#333333`.
- DON'T create custom multi-tier drop shadows; retain the flat architectural aesthetic with `#ededed` borders.
- DON'T use arbitrary unextracted accent colors; stick strictly to `#e63946`, `#bb1717`, and `#f7a71a`.
- DON'T style primary buttons with sharp `0px` corners; use the `50px` pill radius.
- DON'T introduce non-standard sans font families outside `PT Sans` (with monospace reserved for code/Markdown output).

## 9. Accessibility Contract

- **Target Compliance**: WCAG 2.1 AA
- **Primary Body Contrast**: `#333333` on `#ffffff` yields a contrast ratio of `12.63:1` (passes AA and AAA).
- **Secondary Text Contrast**: `#444444` on `#ffffff` yields a ratio of `9.74:1` (passes AA and AAA).
- **Primary Action Contrast**: White `#ffffff` text on crimson `#e63946` buttons (`4.17:1`, paired with weight `500` at `16px`; `#bb1717` on hover yields `6.47:1`).
- **Minimum Target Size**: Primary touch targets are padded to >= `44px` height on mobile viewports.
- **ARIA Standards**: Clear landmarks (`role="button"`, `role="alert"`, `aria-label`) across drop-zone and error banners.

## 10. Responsive Behavior

| Device Category | Media Query | Layout Adaptation |
|---|---|---|
| Mobile Small | `(max-width: 480px)` | Single-column stack, full-width pill buttons, `16px` page margins |
| Tablet Portrait | `(max-width: 767px)` | Single-column stack, controls above output panel |
| Desktop Base | `(min-width: 768px)` | Two-column grid (`360px 1fr`), `20px` gap |
| Desktop Wide | `(min-width: 1200px)` | Max content container fixed at `1200px` with centered margins |

## 11. State Matrix

| Component | Default | Hover | Focus-Visible | Active / Pressed | Disabled |
|---|---|---|---|---|---|
| Primary Pill Button | bg `#e63946`, text `#ffffff`, radius `50px` | bg `#bb1717`, text `#ffffff` | outline `2px solid #fa0101`, offset `2px` | scale `0.98`, bg `#bb1717` | bg `#a5a5a5`, text `#ffffff`, `cursor: not-allowed` |
| Secondary Pill Button | bg `#ffffff`, border `1px solid #bec5d6`, text `#333333` | border `#e63946`, text `#e63946` | outline `2px solid #e63946`, offset `2px` | scale `0.98` | opacity `0.5`, `cursor: not-allowed` |
| Panel / Card | bg `#ffffff`, border `1px solid #ededed`, radius `18px` | border-color `#bec5d6` | outline `2px solid #e63946` | — | opacity `0.6` |
| Drop Zone | bg `#ffffff`, border `2px dashed #bec5d6`, radius `18px` | border `#e63946`, bg `rgba(230, 57, 70, 0.04)` | outline `2px solid #e63946`, offset `2px` | — | — |

## 12. Iconography

- **System Metrics**: Clean stroke icons (`16px`–`24px`) in `#e63946`, `#333333`, or `#727272` matching `Helvetica`'s clean neutral contours (Lucide/Tabler style or minimal inline SVGs).

## 13. Agent Prompt Guide

When asking an AI coding agent to implement UI screens for **ipynb2md** following this design system, use this self-contained specification:

```markdown
Implement a web component for ipynb2md matching this design system:
- Font Family: "PT Sans", sans-serif (monospace for Markdown output & code)
- Text Hierarchy:
  * Hero/H1: 40px-48px, weight 700, line-height 1.2, color #333333
  * Card H3: 24px, weight 700, line-height 28.8px, color #333333
  * Body: 16px, weight 400, line-height 24px, color #333333
  * Metadata/Stat Tag: 12px, weight 500, line-height 12px, color #727272
- Palette:
  * Primary Action: #e63946 (hover: #bb1717)
  * Canvas Background: #ffffff
  * Structural Charcoal: #1f2124
  * Supporting Gray: #444444
  * Border Divider: 1px solid #ededed (inputs/secondary: #bec5d6)
  * Accent Amber: #f7a71a
- Geometry:
  * Buttons: border-radius 50px (pill shape), padding 12px 24px, font-weight 500
  * Cards & Drop-zone: border-radius 18px, border 1px solid #ededed, padding 20px
  * Elevation: flat design, no diffuse shadows except subtle modal overlay rgba(0, 0, 0, 0.5) 0px 0px 10px 0px
- Spacing: 4px base increment; component gap 20px, max-width 1200px, transition 0.3s ease
```
