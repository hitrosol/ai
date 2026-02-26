# Copyright 2026 OCA
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class AiBridge(models.Model):
    _inherit = "ai.bridge"

    result_type = fields.Selection(
        selection_add=[("livechat_message", "Live Chat Message")],
        ondelete={"livechat_message": "set default"},
    )
