{
    "name": "MCP Host for Odoo (AI Agent UI)",
    "summary": "Host/client UI in Odoo to connect to external MCP server and run tools",
    "version": "1.0.0",
    "author": "ERPProject",
    "website": "",
    "license": "LGPL-3",
    "category": "Productivity",
    "depends": ["base", "web"],
    "data": [
        "security/ir.model.access.csv",
        "views/res_config_settings_views.xml",
        "views/mcp_explore_views.xml",
        "views/mcp_chat_views.xml",
        "views/menu.xml"
    ],
    "external_dependencies": {"python": ["requests"]},
    "application": True,
}


