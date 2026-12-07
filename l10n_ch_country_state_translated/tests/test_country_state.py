# Copyright 2026 Camptocamp SA (https://www.camptocamp.com).
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.tests.common import RecordCapturer
from odoo.tools.convert import convert_file

from odoo.addons.base.tests.common import BaseCommon

from ..hooks import post_init_hook


class TestCountryState(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.switzerland = cls.quick_ref("base.ch")
        cls.wallis = cls.quick_ref("base.state_ch_vs")
        for lang in ("fr_CH", "it_IT"):
            cls.env["res.lang"]._activate_lang(lang)
        cls.env["ir.module.module"]._load_module_terms(
            ["l10n_ch_country_state_translated"], ["fr_CH", "it_IT"]
        )

    def test_one_state_per_canton(self):
        """The language copies of the cantons are merged into the cantons.

        Expected:
            - Switzerland has one state per canton, without language copies.
            - The XML ids of the copies point to the canton.
        """
        self.assertNotIn("-", "".join(self.switzerland.state_ids.mapped("code")))
        self.assertEqual(self.env.ref("base.state_ch_vs_fr"), self.wallis)
        self.assertEqual(self.env.ref("base.state_ch_vs_it"), self.wallis)

    def test_translated_name(self):
        """The canton is named in the language of the user."""
        self.assertEqual(self.wallis.name, "Wallis")
        self.assertEqual(self.wallis.with_context(lang="fr_CH").name, "Valais")
        self.assertEqual(self.wallis.with_context(lang="it_IT").name, "Vallese")

    def test_update_base(self):
        """Updating base does not bring the language copies back.

        Scenario:
            1. Load the states data of base again, as an update of base does.
        Expected:
            - No state is created.
            - The cantons are not overwritten with their copies, and keep their
              translations.
        """
        with RecordCapturer(self.env["res.country.state"]) as states:
            convert_file(self.env, "base", "data/res.country.state.csv", {})
        self.assertFalse(states.records)
        self.assertEqual(self.wallis.code, "VS")
        self.assertEqual(self.wallis.name, "Wallis")
        self.assertEqual(self.wallis.with_context(lang="fr_CH").name, "Valais")

    def test_merge_language_copy(self):
        """A language copy of a canton is merged into the canton.

        Scenario:
            1. Create a French copy of Wallis, with an XML id, and a partner
               living there.
            2. Merge the language copies.
        Expected:
            - The partner lives in Wallis.
            - The copy is deleted.
            - Its XML id points to Wallis, and updates of its module keep it so.
        """
        copy = self.env["res.country.state"].create(
            {"name": "Valais", "code": "VS-FR", "country_id": self.switzerland.id}
        )
        xmlid = self.env["ir.model.data"].create(
            {
                "module": "l10n_ch_country_state_translated",
                "name": "test_state_ch_vs_fr",
                "model": "res.country.state",
                "res_id": copy.id,
            }
        )
        partner = self.env["res.partner"].create(
            {"name": "Valaisan", "country_id": self.switzerland.id, "state_id": copy.id}
        )
        post_init_hook(self.env)
        self.assertEqual(partner.state_id, self.wallis)
        self.assertFalse(copy.exists())
        self.assertEqual(xmlid.res_id, self.wallis.id)
        self.assertTrue(xmlid.noupdate)
