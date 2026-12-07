State names are not translatable in standard Odoo. To show Swiss cantons in
their own language, Odoo adds a copy of most cantons for each other official
language
([odoo/odoo#128243](https://github.com/odoo/odoo/pull/128243)):
Wallis (VS), Valais (VS-FR) and Vallese (VS-IT).

As a result, every state list shows all of them: customers pick their canton
among three names in the address form of the e-commerce, and the same canton
ends up split over several records, e.g. for fiscal positions or reports.

This module keeps a single state per canton and translates its name instead.
The three states of Valais, for example, become one state with the code VS,
named Wallis in German, Valais in French and Vallese in Italian:

![Wallis (VS), Valais (VS-FR) and Vallese (VS-IT) merged into one translated state VS](../static/description/merge_cantons.png)

It relies on `base_country_state_translatable`:

- The French and Italian names are loaded as translations of the cantons.
- On installation, the language copies are merged into their canton: the
  records that use them (partners, fiscal positions, ...) now use the canton,
  and the copies are deleted.
- The XML ids of the copies, like `base.state_ch_vs_fr`, now point to the
  canton, so data referencing them keeps working and updating `base` does not
  bring the copies back.

In English, the cantons keep their German names, as in standard Odoo.
