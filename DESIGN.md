---
name: layshah.dev website manager
description: The owner-only workbench at /admin, an Operate-mode surface wearing the public site's slate-and-emerald brand.
colors:
  emerald: "#047857"
  emerald-deep: "#065f46"
  emerald-wash: "#d1fae5"
  emerald-chart-light: "#a7f3d0"
  emerald-chart-light-hover: "#6ee7b7"
  emerald-dark-mode: "#34d399"
  emerald-dark-mode-hover: "#6ee7b7"
  emerald-dark-mode-ink: "#022c22"
  amber-draft: "#d97706"
  amber-draft-ink: "#92400e"
  amber-draft-wash: "#fef3c7"
  amber-draft-dark-mode: "#fbbf24"
  amber-draft-dark-mode-ink: "#fcd34d"
  danger: "#b91c1c"
  danger-wash: "#fee2e2"
  danger-dark-mode: "#f87171"
  canvas: "#f6f8fb"
  surface: "#ffffff"
  panel: "#eef2f6"
  rail: "#e2e8f0"
  hairline: "#e2e8f0"
  hairline-strong: "#cbd5e1"
  ink: "#0f172a"
  ink-muted: "#475569"
  ink-faint: "#5b6b80"
  canvas-dark: "#020617"
  surface-dark: "#0c1426"
  panel-dark: "#08101f"
  rail-dark: "#0b1222"
  hairline-dark: "#1c2638"
  hairline-strong-dark: "#2b384d"
  ink-dark: "#f1f5f9"
  ink-muted-dark: "#a9b6c9"
  ink-faint-dark: "#8b9ab0"
typography:
  page-title:
    fontFamily: "Petrona, Georgia, serif"
    fontSize: "1.75rem"
    fontWeight: 500
    lineHeight: 1.2
    letterSpacing: "-0.01em"
  section-title:
    fontFamily: "Bricolage Grotesque, Helvetica Neue, Arial, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 600
    lineHeight: 1.35
  card-title:
    fontFamily: "Bricolage Grotesque, Helvetica Neue, Arial, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 600
  stat:
    fontFamily: "Bricolage Grotesque, Helvetica Neue, Arial, sans-serif"
    fontSize: "1.625rem"
    fontWeight: 600
    lineHeight: 1.15
    letterSpacing: "-0.01em"
    fontFeature: "tnum"
  body:
    fontFamily: "Bricolage Grotesque, Helvetica Neue, Arial, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.5
  control:
    fontFamily: "Bricolage Grotesque, Helvetica Neue, Arial, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 500
    lineHeight: 1
  meta:
    fontFamily: "Bricolage Grotesque, Helvetica Neue, Arial, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 400
  group-label:
    fontFamily: "Bricolage Grotesque, Helvetica Neue, Arial, sans-serif"
    fontSize: "0.6875rem"
    fontWeight: 600
    letterSpacing: "0.07em"
  rail-label:
    fontFamily: "Bricolage Grotesque, Helvetica Neue, Arial, sans-serif"
    fontSize: "0.6875rem"
    fontWeight: 500
    lineHeight: 1.1
    letterSpacing: "0.01em"
rounded:
  item: "6px"
  control: "8px"
  popover: "10px"
  card: "12px"
  dot: "50%"
spacing:
  hair: "4px"
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "20px"
  xl: "24px"
  2xl: "32px"
components:
  button-primary:
    backgroundColor: "{colors.emerald}"
    textColor: "{colors.surface}"
    typography: "{typography.control}"
    rounded: "{rounded.control}"
    padding: "0 14px"
    height: "36px"
  button-primary-hover:
    backgroundColor: "{colors.emerald-deep}"
    textColor: "{colors.surface}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.control}"
    rounded: "{rounded.control}"
    padding: "0 14px"
    height: "36px"
  button-secondary-hover:
    backgroundColor: "{colors.panel}"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.ink-muted}"
    typography: "{typography.control}"
    rounded: "{rounded.control}"
    padding: "0 14px"
    height: "36px"
  input:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    rounded: "{rounded.control}"
    padding: "8px 12px"
    height: "38px"
  card:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.card}"
  card-head:
    typography: "{typography.card-title}"
    padding: "14px 20px"
  nav-item:
    textColor: "{colors.ink-muted}"
    rounded: "{rounded.control}"
    padding: "0 10px"
    height: "36px"
  nav-item-current:
    backgroundColor: "{colors.emerald-wash}"
    textColor: "{colors.emerald-deep}"
  rail-item:
    textColor: "{colors.ink-muted}"
    typography: "{typography.rail-label}"
    rounded: "{rounded.popover}"
    width: "60px"
    height: "54px"
  segmented:
    backgroundColor: "{colors.panel}"
    rounded: "{rounded.popover}"
    padding: "3px"
  segmented-option-current:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    height: "30px"
  notice:
    backgroundColor: "{colors.emerald-wash}"
    textColor: "{colors.emerald-deep}"
    rounded: "{rounded.control}"
    padding: "10px 14px"
  notice-error:
    backgroundColor: "{colors.danger-wash}"
    textColor: "{colors.danger}"
  status-dot:
    backgroundColor: "{colors.hairline-strong}"
    rounded: "{rounded.dot}"
    size: "7px"
  inbox-badge:
    backgroundColor: "{colors.emerald}"
    textColor: "{colors.surface}"
    height: "18px"
---

# Design System: layshah.dev website manager

Scope. This file records the system of the owner-only website manager at `/admin`, as shipped in `styles/admin.css` and `app/templates/admin/`. Every rule is scoped to `.admin-workspace`, with `--a-*` custom properties redefined under `.dark .admin-workspace`. The **shared brand** (fonts, slate neutrals, emerald accent) comes from `design/system.json` and `styles/design.generated.css`, and those files stay the source of truth for it. The manager re-declares the same families and the same emerald (#047857 light, #34d399 dark) as local tokens. Everything else here (the slate shell, 36px controls, flat 12px cards, the publish track, amber for draft) belongs to the manager alone. It does not describe the public marketing pages, whose type scale (large serif display, pill controls, `radii.control: 9999px`) is a different register.

## Overview

**Creative North Star: "The Calm Workbench"**

A two-level workbench for one owner. A slim icon rail picks the area (Home, Content, Website, More), a tinted section panel lists what is inside with live counts, and the work area stays wide and white. The page reads quiet: slate neutrals, hairline borders, flat cards. Colour shows up only when it carries meaning. Emerald marks the primary action, the current selection and anything live. Amber marks an unpublished draft.

Density is moderate. Body text sits at 15px, controls at 36px and table rows at about 44px, so the screen holds a lot without feeling cramped. Light and dark are built in parallel, and the owner can follow the system setting. The same structure appears in both appearances: in dark mode the canvas sinks to near-black slate, the surfaces lift a step and the emerald brightens to mint.

The signature is the **publish track**: three 7px dots joined by hairlines, always read with a text label beside them. It shows where every entry stands between draft and live.

**Key Characteristics:**
- Icon rail (76px) plus section panel (236px, or 208px from 1024 to 1199px), sticky on laptop and larger; a drawer on smaller screens.
- Flat surfaces with 1px hairlines and a barely-there ambient shadow; a real lift only on popovers.
- One sans family for all UI; the Petrona serif only on the page title.
- Emerald means action, selection or live. Amber means draft. Nothing else gets a hue.
- Tabular numerals on every number column, stat and axis.

## Colors

Cool slate neutrals that do the work, one emerald voice, and amber held back for drafts.

### Primary
- **Trust Emerald** (#047857 light / #34d399 dark): the primary button, the current nav item's ink, focus outlines and the input ring, the "visitors" bars and ranked-list fills, links and the live state of the publish track. In dark mode the primary button flips to dark ink (#022c22) on the mint fill.
- **Deep Emerald** (#065f46): primary button hover, plus the ink on emerald washes (current nav item, success notice) in light mode.
- **Emerald Wash** (#d1fae5 light / emerald at 14% opacity in dark): the current nav item, success notices, text selection and the brand tile behind the rail mark.
- **Chart Mint** (#a7f3d0 light / emerald at 26% in dark, hover #6ee7b7 / 42%): the "page views" bars, drawn behind the solid emerald "visitors" bars so the two series read as one family.

### Secondary
- **Draft Amber** (#d97706 light / #fbbf24 dark; ink #92400e / #fcd34d; wash #fef3c7 / 14%): only for unpublished state. That covers the draft dot and the third dot of "unpublished changes" on the publish track, the status label beside them, and downward stat changes.

### Tertiary
- **Danger Red** (#b91c1c light / #f87171 dark; wash #fee2e2 / 14%): error notices only.

### Neutral
- **Canvas** (#f6f8fb / #020617): the page behind everything; the toolbar and save bar take it at 92-94% with a blur.
- **Surface** (#ffffff / #0c1426): cards, inputs, secondary buttons, popovers.
- **Panel** (#eef2f6 / #08101f): the section panel, the drawer, the segmented-control track, secondary-button hover, and the table header tint (55%).
- **Rail** (#e2e8f0 light / #0b1222 dark): the icon rail, one slate step off the panel. Rail ink is #475569 / #a9b6c9, and the current rail item is emerald at 12% / 16% with emerald ink.
- **Hairline** (#e2e8f0 / #1c2638) and **Strong Hairline** (#cbd5e1 / #2b384d): card and row dividers; control borders, empty track dots and chart "no data" bars.
- **Ink** (#0f172a / #f1f5f9), **Muted Ink** (#475569 / #a9b6c9), **Faint Ink** (#5b6b80 / #8b9ab0): text, then secondary text and nav, then notes, axis labels, counts and placeholders.

### Named Rules
**The Meaning-Only Hue Rule.** Emerald appears only for the primary action, the current selection, focus and live data. Amber appears only for draft or unpublished state. Red appears only for errors. Every other pixel is slate.

**The Two-Appearance Rule.** Every `--a-*` colour token has a light value and a `.dark` value. A new token is not done until both exist.

## Typography

**Display Font:** Petrona (with Georgia, serif), from the shared brand
**Body Font:** Bricolage Grotesque (with Helvetica Neue, Arial, sans-serif), from the shared brand

**Character:** A practical grotesque runs the whole tool. A single serif page title is the only nod to the public site's editorial voice.

### Hierarchy
- **Page title** (Petrona 500, 1.75rem, 1.2, -0.01em): the one `h1` per screen ("Overview", "Projects").
- **Section title** (Bricolage 600, 1.0625rem, 1.35): `h2`/`h3` headings and the summaries of collapsible panels inside the work area.
- **Card title** (Bricolage 600, 0.9375rem): card headers, with an optional muted 0.8125rem note inline or right-aligned.
- **Stat** (Bricolage 600, 1.625rem, 1.15, -0.01em, tabular): figures in the stat strip.
- **Body** (Bricolage 400, 0.9375rem, 1.5): base text and input text. Intro paragraphs stop at 64ch, fine print at 80ch.
- **Control** (Bricolage 500-600, 0.875rem): buttons, nav links, table cells.
- **Meta** (0.8125rem) and **Small** (0.75rem): notes, sub-labels, axis ticks, table headers (500, faint, sentence case).
- **Group label** (Bricolage 600, 0.6875rem, 0.07em, uppercase, faint): only for the group headings inside the section panel and drawer.
- **Rail label** (Bricolage 500, 0.6875rem, 1.1): the word under each rail icon.

### Named Rules
**The One Serif Rule.** Petrona is used only for the page title. Card, section, stat and control text is always Bricolage Grotesque.

**The Tabular Figures Rule.** Every number that can sit next to another number (stats, table numbers, counts, chart axes and peak) uses `font-variant-numeric: tabular-nums` and is right-aligned in tables.

## Layout

- **Shell (1024px and up):** a sticky full-height sidebar grid of a 76px rail plus a 236px panel (208px from 1024 to 1199px), then the stage. The stage has a sticky 56px toolbar with breadcrumb ("Area / Page") on the left and appearance select, View website and the New menu on the right.
- **Below 1024px:** the rail and panel are hidden. A Menu button in the toolbar opens a `<dialog>` drawer (up to 320px, panel-tinted) holding the same nav. Below 640px the toolbar keeps only Menu, the page name and New, and table columns marked as wide drop out.
- **Work area:** centred, max 1240px. Padding is 24px 16px 72px, or 28px 32px 80px on laptop. It is a container-query context (`admin-content`), and the vertical rhythm between blocks is 20px.
- **Content grids respond to the container, not the viewport:** the overview splits into 1fr / 340px from 980px of container width; paired cards go two-up from 760px; the stat strip goes from 2 to 4 (or 5) columns from 640px; editors split into 1fr / 320px from 960px.
- **Spacing rhythm:** steps of 4, 8, 12, 16, 20, 24, 32px. Cards pad 14-20px horizontally at 20px; table cells pad 11px 16px, widening to 20px at the row ends.
- **Signed-out pages** (sign in, setup) collapse to a single 440px column with 8vh of top space.

## Elevation & Depth

Mostly flat with tonal layering: canvas, panel, rail and surface are separate slate steps, and hairlines do the separating. Shadows are there only as a faint ambient edge on cards and as a real lift on anything that floats.

### Shadow Vocabulary
- **Ambient edge** (`box-shadow: 0 1px 2px rgba(15,23,42,.05), 0 2px 8px rgba(15,23,42,.04)`; dark `0 1px 2px rgba(0,0,0,.4)`): every card and panel, plus the selected segment of a segmented control.
- **Pop** (`box-shadow: 0 4px 10px rgba(15,23,42,.08), 0 16px 32px rgba(15,23,42,.12)`; dark `0 8px 28px rgba(0,0,0,.55)`): the New menu and the in-row Move popover only.
- **Focus ring** (`box-shadow: 0 0 0 3px rgba(4,120,87,.22)`; dark emerald at 28%): focused inputs, the editor canvas and the targeted inquiry.
- **Frosted bars:** the toolbar and the editor save bar are sticky, canvas-tinted at 92-94% with a `backdrop-filter` blur, and end in a hairline.

### Named Rules
**The Float-Only Lift Rule.** Only things that float above the page (menus, popovers) get the pop shadow. Cards never lift on hover. Hover changes background tint (3-6% ink) or colour, never position.

## Shapes

Gently rounded, never pill-shaped controls. Cards and the editor sections use 12px; buttons, inputs, nav items, notices and thumbnails use 8px; menus, popovers, the segmented track and rail items use 10px; menu rows use 6px and segments 7px. The only fully round forms are status indicators: the 7px publish-track dots and the 18px inbox count badge. Borders are always 1px hairlines; the one dashed border marks the "add a section" drop zone in the editor. Icons are one stroke set on a 24px grid (1.75 stroke, round caps and joins, `currentColor`), drawn at 18px by default, 20px in the rail, 16px inside buttons and 14px in card links.

## Components

### Buttons
Compact and square-shouldered, all 36px tall.
- **Shape:** 8px radius, 0 14px padding, Bricolage 600 0.875rem, an optional 16px leading icon with an 8px gap.
- **Primary:** emerald fill with white ink (dark ink in dark mode). Hover darkens to Deep Emerald; press nudges down 1px. There is one primary per region: Publish in the save bar, New in the toolbar, Add in a list heading.
- **Secondary:** surface fill, strong hairline border, ink text; hover goes to the panel tint and the faint-ink border. Used for Save draft, Preview changes and Move.
- **Ghost:** transparent with muted ink; hover adds a 6% ink tint. Used for View website.
- **Disabled:** 50% opacity with a not-allowed cursor.

### Segmented control
A panel-tinted track (3px padding, 10px radius, hairline border) holding 30px segments. The current segment becomes a surface chip with the ambient shadow. Used for time ranges on Visitors.

### Cards / Containers
- **Corner Style:** 12px.
- **Background:** Surface, with a 1px hairline border and the ambient edge shadow.
- **Header:** 14px 20px with a bottom hairline. The card title sits left; a faint note or an emerald "link with arrow" sits right, and the arrow nudges 2px on hover.
- **Inside:** lists and tables run edge to edge with hairline row dividers and a 3% ink hover tint; empty states are a 20px plain-language paragraph.
- **Collapsible panels** (`details`): 16px 24px summary with a rotating chevron and a hairline under the open summary.

### Inputs / Fields
- **Style:** surface fill, strong hairline border, 8px radius, 38px minimum (textareas 96px, vertically resizable), 8px 12px padding. Selects use a custom chevron.
- **Label:** 0.875rem 500 above the field with a 6px gap, help text muted at 0.8125rem.
- **Hover / Focus:** hover moves the border to faint ink. Focus turns the border emerald and adds the 3px emerald ring.
- **Native controls:** checkboxes, radios and ranges take `accent-color` emerald.

### Navigation
- **Rail:** items are 60px wide and 54px tall with a 20px icon over a 0.6875rem label, 10px radius. Hover gets a 6-7% tint; the current area gets the emerald-tinted fill and emerald ink. The brand tile at the top is a 44px emerald-wash square carrying the site's compact mark or uploaded logo. Site and Sign out sit at the bottom. The Inbox item carries an emerald count badge.
- **Section panel:** uppercase group label, then 36px links in muted ink with a right-aligned tabular count. Hover adds a 6% ink tint; the current page gets an emerald wash with Deep Emerald 600 ink.
- **Sub-navigation:** text tabs over a hairline, with a 2px emerald underline on the current tab.
- **Breadcrumb:** "Area / Page" in the toolbar, with the page name in ink 600.

### Tables
Sentence-case 0.75rem faint headers on a 55% panel tint. Rows are 11px 16px with hairline dividers and a 2.5% ink hover. Numbers are right-aligned and tabular, and each row's title links in ink, turning emerald and underlined on hover. Row actions are quiet 0.8125rem muted links; "Move" opens a 260px popover with the pop shadow.

### Charts
Server-drawn SVG with no client library. The daily chart pairs Chart Mint "page views" bars with solid emerald "visitors" bars, has two dashed hairline gridlines and labels the peak value at the top right. It is 168px tall, or 220px on the Visitors page. Ranked lists put a 4px emerald fill bar on a hairline track under each row. Stat changes use emerald for up, amber ink for down, and faint ink for no change or no earlier data.

### Publish Track (signature)
Three 7px dots joined by 9px hairlines, always followed by a text label (0.8125rem):
- **Draft:** first dot amber, rest strong hairline; label "Draft" in amber ink.
- **Published · Unpublished changes:** first two dots and their joining line emerald, third dot amber; label in amber ink.
- **Published:** all three dots and lines emerald; label in muted ink.

It appears on every entry row and in the editor header. The dots are `aria-hidden`; the label carries the meaning.

### Editor save bar
Sticky under the toolbar on a frosted canvas tint, with a polite live status line on the left. On the right are Save draft and Preview changes (secondary) and Publish (primary), in that order.

## Do's and Don'ts

### Do:
- **Do** scope every manager rule under `.admin-workspace` and read colours from the `--a-*` tokens, giving each a light and a `.dark` value.
- **Do** keep controls at 36px with an 8px radius, and keep one primary emerald button per region.
- **Do** show entry state with the publish track plus its text label, never colour alone.
- **Do** use tabular numerals for every stat, count and number column, and right-align numbers in tables.
- **Do** draw icons from the single stroke set (24px grid, 1.75 stroke, `currentColor`) as inline SVG.
- **Do** lay out work-area grids with container queries on `admin-content`, not viewport media queries.
- **Do** show real data only, and write empty states as one plain sentence about what will appear and when.

### Don't:
- **Don't** use pill-shaped buttons, inputs or links; full rounding is only for status dots and the count badge.
- **Don't** use emerald for decoration, or amber for anything other than unpublished state.
- **Don't** set card, section or control text in Petrona; the serif is only for the page title.
- **Don't** lift cards on hover or give in-flow content the pop shadow; it belongs to menus and popovers.
- **Don't** put inline styles in admin templates; chart geometry uses SVG attributes and colour comes from classes.
