"""MCP prompt handlers for guided Odoo workflows.

This module exposes MCP prompts that hosts can fetch to guide the LLM
for tool discovery, planning, and CRUD confirmations.
"""

from __future__ import annotations

from typing import Any, Dict

from mcp.server.fastmcp import FastMCP

from .access_control import AccessController
from .config import OdooConfig
from .logging_config import get_logger
from .odoo_connection import OdooConnection

logger = get_logger(__name__)


class OdooPromptHandler:
    """Registers MCP prompt templates for Odoo operations."""

    def __init__(
        self,
        app: FastMCP,
        connection: OdooConnection,
        access_controller: AccessController,
        config: OdooConfig,
    ) -> None:
        self.app = app
        self.connection = connection
        self.access_controller = access_controller
        self.config = config

        self._register_prompts()

    def _gather_context(self) -> Dict[str, Any]:
        """Collect dynamic context used in prompt bodies."""
        models = self.access_controller.get_enabled_models()
        model_lines = [
            f"- {m['model']} ({m['name']})" for m in models
        ]
        model_list_text = "\n".join(model_lines[:50])  # avoid oversized prompts

        resource_examples = [
            "odoo://{model}/record/{record_id}",
            "odoo://{model}/search",
            "odoo://{model}/count",
            "odoo://{model}/fields",
        ]

        return {
            "models_text": model_list_text,
            "resource_examples": resource_examples,
            "base_url": self.config.url,
        }

    def _register_prompts(self) -> None:
        ctx = self._gather_context()

        @self.app.prompt()
        def odoo_tool_primer() -> str:
            """Explain how to use Odoo MCP tools and resources effectively."""
            return (
                "You are an Odoo assistant. Prefer MCP tools for queries with filters, pagination, or field selection.\n"
                "Use resources for quick reads without query params.\n\n"
                "Available resource URI templates (no query parameters):\n"
                f"- {ctx['resource_examples'][0]}\n- {ctx['resource_examples'][1]}\n- {ctx['resource_examples'][2]}\n- {ctx['resource_examples'][3]}\n\n"
                "Enabled models (subset):\n"
                f"{ctx['models_text']}\n\n"
                "Common tools: search_records, get_record, create_record, update_record, delete_record, list_models, list_resource_templates.\n"
                "When creating/updating, ask for confirmation if side-effects are present."
            )

        @self.app.prompt()
        def search_read_plan() -> str:
            """Few-shot style plan for search then read with field selection."""
            return (
                "Plan: (1) Determine correct model. (2) Draft an Odoo domain list. (3) Call tools.search_records with fields smart defaults (or specific fields)."
                " (4) If needed, call tools.get_record for details. (5) Present concise results."
            )

        @self.app.prompt()
        def crud_confirmation() -> str:
            """Template to ask user confirmation before performing write operations."""
            return (
                "Before any create/update/delete, summarize intent (model, fields or record_id) and ask the user to confirm."
            )


def register_prompts(
    app: FastMCP,
    connection: OdooConnection,
    access_controller: AccessController,
    config: OdooConfig,
) -> OdooPromptHandler:
    handler = OdooPromptHandler(app, connection, access_controller, config)
    logger.info("Registered Odoo MCP prompts")
    return handler


