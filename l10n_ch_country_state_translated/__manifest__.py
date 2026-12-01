# Copyright 2026 Camptocamp SA (https://www.camptocamp.com).
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

{
    "name": "Switzerland - Translated Cantons",
    "summary": "One translated state per canton instead of one per language",
    "version": "19.0.1.0.0",
    "category": "Localization",
    "website": "https://github.com/OCA/l10n-switzerland",
    "author": "Camptocamp, Odoo Community Association (OCA)",
    "maintainers": ["ivantodorovich"],
    "license": "AGPL-3",
    "depends": ["base_country_state_translatable"],
    "data": ["data/res.country.state.csv"],
    "post_init_hook": "post_init_hook",
}
