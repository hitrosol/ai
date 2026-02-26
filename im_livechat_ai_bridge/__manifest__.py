# Copyright 2026 OCA
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "Live Chat AI Bridge",
    "version": "16.0.1.0.0",
    "category": "Live Chat",
    "summary": "Add an AI Response step type to chatbot scripts powered by ai_oca_bridge",
    "author": "Odoo Community Association (OCA)",
    "website": "https://github.com/OCA/ai",
    "license": "AGPL-3",
    "depends": [
        "im_livechat",
        "ai_oca_bridge",
        "ai_oca_bridge_extra_parameters",
    ],
    "data": [
        "views/chatbot_script_step_views.xml",
    ],
    "demo": [
        "demo/demo.xml",
    ],
    "development_status": "Beta",
    "installable": True,
    "application": False,
}
