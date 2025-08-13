from __future__ import annotations

from odoo import api, fields, models

from .mcp_client import MCPClientConfig, MCPHttpClient


class McpChatSession(models.Model):
    _name = "mcp.chat.session"
    _description = "MCP Chat Session"

    name = fields.Char(required=True, default="New Session")
    message_ids = fields.One2many("mcp.chat.message", "session_id", string="Messages")
    last_result = fields.Text(readonly=True)

    def _make_client(self) -> MCPHttpClient:
        IrConfig = self.env["ir.config_parameter"].sudo()
        base_url = IrConfig.get_param("mcp_host_odoo.base_url", default="http://localhost:8000/mcp/")
        api_key = IrConfig.get_param("mcp_host_odoo.api_key") or None
        return MCPHttpClient(MCPClientConfig(base_url=base_url, api_key=api_key))

    def action_call_tool(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "res_model": "mcp.call.tool.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_session_id": self.id},
        }


class McpChatMessage(models.Model):
    _name = "mcp.chat.message"
    _description = "MCP Chat Message"
    _order = "id asc"

    session_id = fields.Many2one("mcp.chat.session", required=True, ondelete="cascade")
    role = fields.Selection([("user", "User"), ("assistant", "Assistant"), ("tool", "Tool"), ("observation", "Observation")], required=True)
    content = fields.Text(required=True)
    tool_name = fields.Char()
    tool_args = fields.Text()



