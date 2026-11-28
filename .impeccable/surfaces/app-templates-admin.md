---
version: 1
slug: "app-templates-admin"
primary_target: "app/templates/admin"
related_targets: []
---

# Surface: website manager (/admin)

Scope: every owner-only screen under /admin (overview, content lists, editors, website settings, images, inquiries, visitors). Mode: Operate. Laptop-first; phone usable for quick checks. Light, dark and system appearance.

Audience and job: the single site owner editing projects/articles/Tools/guides, checking visitors and clicks, reading inquiries, changing homepage text. Constraints: keep every existing route, form field, name attribute, CSRF token and behaviour; brand from design/system.json; real data only (no invented numbers on the live screens).

## Direction contract

THESIS: A calm two-level workbench: a slim icon rail chooses the area, a section panel lists what is inside it with live counts, and the work area stays wide. Refuses the current single long sidebar of equal links, pill-shaped controls and oversized serif headings.

OWN-WORLD: Slate shell one step darker than the work surface (light: #e2e8f0 rail; dark: #0b1222 rail); cards are flat panels with 1px borders and 12px radius; controls are 34-36px tall with 8px radius (no pills); emerald accent only for primary action, current selection and "live" state; amber for draft. Bricolage Grotesque for all UI text at a fixed 1.125-1.2 scale; Petrona only for the page title.

STORY: The owner opens the manager, sees at once how the site is doing (visitors, clicks, inquiries) and what they last touched, then jumps to any area in one or two clicks.

FIRST VIEWPORT: 76px icon rail (brand tile top, Home, Inbox with count, Content, Website, More; Site and Sign out at bottom); 248px section panel with uppercase group labels and counts; top bar with breadcrumb left, View website + New menu + primary action right; overview body in a 1fr / 360px grid: visitors card (4 stats + 14-day bar chart) and recently-edited table left, inquiries and top pages right.

FORM: Icon rail + section panel, position 6 of 7 on the grounded list (dealt lead). seed:049bb78cf544eb3d

SIGNATURE: the publish track, three dots joined by hairlines (draft, preview/changes, live) on every entry row and the editor header, emerald when live, amber when only a draft.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance

## Recorded deviations from the sketch
- Visitors & clicks lives in the Home panel and Images in the Content panel rather than as rail areas; "More" holds the former Advanced pages (logo concepts, design reference, prototype).
- "Your content" stays on the overview side column below Top pages: tests rely on its counts markup.
- The brand tile carries the site identity include (compact mark or uploaded logo) so a published logo still shows in the manager.
