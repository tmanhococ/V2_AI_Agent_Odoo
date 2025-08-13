from __future__ import annotations

from odoo import api, fields, models

from .mcp_client import MCPClientConfig, MCPHttpClient


class McpExplore(models.TransientModel):
    _name = "mcp.explore"
    _description = "Explore MCP capabilities"

    tools_json = fields.Text(readonly=True)
    models_json = fields.Text(readonly=True)
    templates_json = fields.Text(readonly=True)

    def _make_client(self) -> MCPHttpClient:
        IrConfig = self.env["ir.config_parameter"].sudo()
        base_url = IrConfig.get_param("mcp_host_odoo.base_url", default="http://localhost:8000/mcp/")
        api_key = IrConfig.get_param("mcp_host_odoo.api_key") or None
        return MCPHttpClient(MCPClientConfig(base_url=base_url, api_key=api_key))

    def action_refresh(self):
        client = self._make_client()
        client.initialize()
        tools = client.tools_list()
        models_list = client.tools_call("list_models", {})
        templates = client.tools_call("list_resource_templates", {})

        self.write({
            "tools_json": tools and tools.get("result") and str(tools.get("result")) or "",
            "models_json": models_list and models_list.get("result") and str(models_list.get("result")) or "",
            "templates_json": templates and templates.get("result") and str(templates.get("result")) or "",
        })
        return True


