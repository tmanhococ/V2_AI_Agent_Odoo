from __future__ import annotations

from odoo import _, api, fields, models

from .mcp_client import MCPClientConfig, MCPHttpClient


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    mcp_base_url = fields.Char(string="MCP Server URL", config_parameter="mcp_host_odoo.base_url", default="http://localhost:8000/mcp/")
    mcp_api_key = fields.Char(string="MCP API Key", config_parameter="mcp_host_odoo.api_key")
    mcp_health = fields.Selection(
        [("unknown", "Unknown"), ("online", "Online"), ("offline", "Offline")],
        string="MCP Status",
        compute="_compute_mcp_health",
        store=False,
    )

    @api.depends("mcp_base_url", "mcp_api_key")
    def _compute_mcp_health(self):
        for rec in self:
            try:
                client = MCPHttpClient(MCPClientConfig(base_url=rec.mcp_base_url or "", api_key=rec.mcp_api_key or None))
                rec.mcp_health = "online" if client.healthcheck() else "offline"
            except Exception:
                rec.mcp_health = "offline"

    def action_test_connection(self):
        self.ensure_one()
        client = MCPHttpClient(MCPClientConfig(base_url=self.mcp_base_url or "", api_key=self.mcp_api_key or None))
        ok = client.healthcheck()
        message = _("MCP connection OK") if ok else _("Failed to connect to MCP server")
        level = "success" if ok else "warning"
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {"title": "MCP", "message": message, "type": level, "sticky": False},
        }


