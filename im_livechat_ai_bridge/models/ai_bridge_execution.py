# Copyright 2026 OCA
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields, models


class AiBridgeExecution(models.Model):
    _inherit = "ai.bridge.execution"

    livechat_response_text = fields.Text(
        string="Live Chat AI Response",
        readonly=True,
        help="Text response extracted from the AI endpoint, used by the Live Chat AI step.",
    )

    def _process_response_livechat_message(self, response):
        """Extract plain text from the AI response and store it for the chatbot step.

        Supports multiple common response formats:
        - {"message": "..."}                                  (generic)
        - {"body": "..."}                                     (generic)
        - {"response": "..."}                                 (generic)
        - {"choices": [{"message": {"content": "..."}}]}      (OpenAI-compatible)
        """
        choices = response.get("choices") or []
        text = (
            response.get("message")
            or response.get("body")
            or (choices[0].get("message", {}).get("content") if choices else None)
            or response.get("response")
            or ""
        )
        self.livechat_response_text = text
        return {"text": text}
