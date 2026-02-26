# Copyright 2026 OCA
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import logging

from odoo import fields, models
from odoo.tools import plaintext2html

_logger = logging.getLogger(__name__)


class ChatbotScriptStep(models.Model):
    _inherit = "chatbot.script.step"

    step_type = fields.Selection(
        selection_add=[("free_input_ai", "AI Response")],
        ondelete={"free_input_ai": "cascade"},
    )
    ai_bridge_id = fields.Many2one(
        "ai.bridge",
        string="AI Bridge",
        ondelete="set null",
        help=(
            "AI Bridge configuration to use for generating responses. "
            "Configure Extra Parameters on the bridge to send conversation history "
            "and the visitor's message to your AI endpoint."
        ),
    )

    # ------------------------------------------------------------------
    # Chatbot flow overrides
    # ------------------------------------------------------------------

    def _process_step(self, mail_channel):
        """Override to handle the 'free_input_ai' step type.

        On first entry (different step was active before): post the greeting message.
        On re-entry (looping back after the visitor sent a message): call the AI,
        post the response, and stay on this step. If the AI call fails, fall back
        to forwarding the visitor to a human operator.
        """
        self.ensure_one()
        if self.step_type != "free_input_ai":
            return super()._process_step(mail_channel)

        already_active = mail_channel.chatbot_current_step_id == self
        mail_channel.chatbot_current_step_id = self.id

        if not already_active:
            # First entry: post the initial question/greeting from self.message
            return mail_channel._chatbot_post_message(
                self.chatbot_script_id, plaintext2html(self.message or "")
            )

        # Re-entry: visitor just sent a message → call AI
        ai_text = self._call_ai_for_livechat(mail_channel)
        if ai_text:
            return mail_channel._chatbot_post_message(
                self.chatbot_script_id, plaintext2html(ai_text)
            )

        # AI failed or returned empty → forward to a human operator
        _logger.warning(
            "AI bridge returned no response for channel %s; forwarding to operator.",
            mail_channel.id,
        )
        return self._process_step_forward_operator(mail_channel)

    def _process_answer(self, mail_channel, message_body):
        """Override for 'free_input_ai': loop back to self so the AI can respond.

        For all other step types the default behaviour (move to next step) is preserved.
        """
        self.ensure_one()
        if self.step_type == "free_input_ai":
            # Stay on the same step; _process_step will handle the AI call
            return self
        return super()._process_answer(mail_channel, message_body)

    def _is_last_step(self, mail_channel=False):
        """Override for 'free_input_ai': the step is never the last one.

        Without this override, a 'free_input_ai' step at the end of the script would
        make the frontend hide the input box after the greeting message.
        """
        if self.step_type == "free_input_ai":
            return False
        return super()._is_last_step(mail_channel=mail_channel)

    # ------------------------------------------------------------------
    # AI call helper
    # ------------------------------------------------------------------

    def _call_ai_for_livechat(self, mail_channel):
        """Create an ai.bridge.execution for the given channel and call the AI endpoint.

        The payload is enriched by ai_oca_bridge_extra_parameters formulas configured
        on self.ai_bridge_id (e.g. conversation history, visitor message, system prompt).

        :param mail_channel: the mail.channel record of the live chat session.
        :return: AI response as a plain-text string, or None on failure.
        :rtype: str or None
        """
        self.ensure_one()
        if not self.ai_bridge_id:
            _logger.warning(
                "No AI Bridge configured on chatbot step %s (%s).", self.id, self.message
            )
            return None
        try:
            model_id = self.env["ir.model"]._get("mail.channel")
            execution = self.env["ai.bridge.execution"].create(
                {
                    "ai_bridge_id": self.ai_bridge_id.id,
                    "model_id": model_id.id,
                    "res_id": mail_channel.id,
                }
            )
            result = execution._execute()
            return result.get("text") if result else None
        except Exception:
            _logger.exception(
                "AI bridge call failed for live chat channel %s.", mail_channel.id
            )
            return None
