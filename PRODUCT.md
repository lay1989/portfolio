# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
- **Visitors to layshahdev.com:** prospective clients of Lay Shah, a freelance web developer and designer, judging the work and deciding whether to get in touch.
- **The owner (one person):** signs in to the website manager at `/admin` to run the site. Works mostly on a laptop or desktop; the phone is for quick checks.

## Product Purpose
A portfolio and lead site for a freelance web developer, with a private owner-only content manager. Success: visitors see credible work and get in touch; the owner can keep content current and see how the site is doing without help.

## Operating Context
Owner tasks, all frequent (confirmed 22 Nov 2026):
- write and update projects, blog articles, Tools and guides (draft → preview → publish, with revision history);
- check visitors and clicks (page views, sources, which actions people take);
- read inquiries sent through the contact form;
- change homepage text, branding/navigation and contact details.

## Capabilities and Constraints
- Flask + SQLite on one small Oracle VM (1 OCPU, 1 GB) behind nginx; Jinja templates; Tailwind-built CSS. No third-party services.
- Single owner account; sessions last 14 days from the last admin visit.
- Privacy is a deliberate stance: nginx and Gunicorn logs omit URLs, cookies and form data.
- Visitor tracking must be first-party and cookie-free: no consent banner, no raw IPs stored, no third-party scripts. It cannot recognise a returning visitor on a later day, and that trade-off is accepted.

## Brand Commitments
- Name and logo: "lay shah" wordmark with the Y mark (`app/templates/identity.html`).
- The admin keeps the public site's brand (logo, mint accent, fonts) and is not a separate identity.
- Brand fonts and colours come from `design/system.json` (as of 22 Nov 2026: Bricolage Grotesque, Petrona, slate neutrals, emerald accent #047857 light / #34d399 dark).
- Light and dark appearance, plus following the system setting.

## Evidence on Hand
Real projects, articles, Tools and guides live in the database. Inquiry and visitor numbers are real data only; never fabricate them.

## Product Principles
1. The owner should never need a developer to change what the site says.
2. Nothing goes live by accident: drafts, previews and explicit publishing.
3. Respect visitors: count what helps the business, collect nothing that identifies a person.
