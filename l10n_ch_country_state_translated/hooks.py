# Copyright 2026 Camptocamp SA (https://www.camptocamp.com).
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).


def post_init_hook(env):
    """Merge the language copies of the Swiss cantons into their canton.

    Odoo ships a copy of a canton for each of its other official languages,
    e.g. ``VS-FR`` (Valais) and ``VS-IT`` (Vallese) next to ``VS`` (Wallis).
    This module translates the canton instead, so the copies are not needed.
    """
    states = env["res.country.state"].search(
        [("country_id", "=", env.ref("base.ch").id)]
    )
    cantons = {state.code: state for state in states if "-" not in state.code}
    for state in states:
        canton_code, _sep, language = state.code.partition("-")
        if language and canton_code in cantons:
            _merge_state(env, state, cantons[canton_code])


def _merge_state(env, state, canton):
    """Move everything that refers to ``state`` to ``canton``, and delete it."""
    # With noupdate, updating base neither recreates the copy nor overwrites
    # the canton with it.
    env["ir.model.data"].search(
        [("model", "=", state._name), ("res_id", "=", state.id)]
    ).write({"res_id": canton.id, "noupdate": True})
    # Generic merge helpers of the partner merge wizard, as used by account:
    # https://github.com/odoo/odoo/blob/370e0c99715b/addons/account/wizard/account_merge_wizard.py#L163-L167
    merge_wizard = env["base.partner.merge.automatic.wizard"]
    merge_wizard._update_foreign_keys_generic(state._name, state, canton)
    merge_wizard._update_reference_fields_generic(state._name, state, canton)
    state.unlink()
