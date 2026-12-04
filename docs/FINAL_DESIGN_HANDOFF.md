# Craft Living — Final Design Handoff

This package consolidates the visual redesign into one coherent Flask/Jinja implementation.

## Design direction
- Warm, premium furniture-store identity using walnut, parchment, paper, sage, and restrained brass accents.
- Fraunces display typography paired with Inter for interface text.
- Customer storefront, account pages, cart, checkout, order history, and receipts share one visual language.
- Staff workspace uses a quieter, denser layout with a dark walnut navigation rail and consistent data panels.
- Responsive layouts are included for desktop, tablet, and mobile widths.

## Scope
This is a design-only update. Existing Flask routes, template variables, form names, database interactions, authentication behavior, and order workflows are retained. No database schema, payment gateway, new authentication flow, or business logic was added.

## Run locally
1. Extract the ZIP into a working folder.
2. Activate your existing virtual environment.
3. Confirm your local `.env` contains the correct database connection values. Do not share or commit this file.
4. Run `python app.py` and open the local URL shown in the terminal.
5. Review the customer pages and staff portal at desktop and mobile widths.

## Notes
- Google Fonts and the existing remote furniture photography require an internet connection.
- The included `.env.example` is a template only. Create your own local `.env` from it if needed.
- This ZIP does not change the copy of the project on your computer automatically; extract it into a separate folder first so you can compare and keep a backup.
