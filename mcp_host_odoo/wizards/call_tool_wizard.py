from __future__ import annotations

import json

from odoo import api, fields, models

from ..models.mcp_client import MCPClientConfig, MCPHttpClient


class McpCallToolWizard(models.TransientModel):
    _name = "mcp.call.tool.wizard"
    _description = "Call MCP Tool"

    session_id = fields.Many2one("mcp.chat.session", required=True)
    tool_name = fields.Char(string="Tool Name", required=True)
    arguments_json = fields.Text(string="Arguments (JSON)", default="{}")

    def _make_client(self) -> MCPHttpClient:
        IrConfig = self.env["ir.config_parameter"].sudo()
        base_url = IrConfig.get_param("mcp_host_odoo.base_url", default="http://localhost:8000/mcp/")
        api_key = IrConfig.get_param("mcp_host_odoo.api_key") or None
        return MCPHttpClient(MCPClientConfig(base_url=base_url, api_key=api_key))

    def action_call(self):
        self.ensure_one()
        client = self._make_client()
        client.initialize()
        try:
            args = json.loads(self.arguments_json or "{}")
            if not isinstance(args, dict):
                raise ValueError("Arguments must be a JSON object")
        except Exception as e:
            raise ValueError(f"Invalid JSON: {e}")

        result = client.tools_call(self.tool_name, args)
        # Append messages to the session
        self.env["mcp.chat.message"].create({
            "session_id": self.session_id.id,
            "role": "tool",
            "content": f"{self.tool_name}({args})",
            "tool_name": self.tool_name,
            "tool_args": json.dumps(args),
        })

        self.env["mcp.chat.message"].create({
            "session_id": self.session_id.id,
            "role": "observation",
            "content": json.dumps(result.get("result", result), ensure_ascii=False),
        })

        self.session_id.write({"last_result": json.dumps(result.get("result", result), ensure_ascii=False)})
        return {"type": "ir.actions.act_window_close"}


