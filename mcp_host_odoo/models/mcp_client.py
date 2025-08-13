from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Dict, Optional

import requests


@dataclass
class MCPClientConfig:
    base_url: str
    api_key: Optional[str] = None


class MCPHttpClient:
    """Minimal HTTP client for FastMCP streamable-http transport.

    Notes:
    - Server expects POST to base_url (e.g., http://localhost:8000/mcp/)
    - Responses are text/event-stream with lines starting with 'data:' containing JSON objects
    - Maintain mcp-session-id header across requests
    """

    def __init__(self, config: MCPClientConfig):
        self.config = config
        self.session = requests.Session()
        self.session_id: Optional[str] = None

        if self.config.api_key:
            self.session.headers.update({"Authorization": f"Bearer {self.config.api_key}"})

    def _parse_sse(self, text: str) -> Optional[Dict[str, Any]]:
        for line in text.splitlines():
            if line.startswith("data:"):
                payload = line[5:].strip()
                try:
                    event = json.loads(payload)
                    return event
                except json.JSONDecodeError:
                    continue
        return None

    def _post(self, method: str, params: Dict[str, Any], request_id: Optional[int] = None) -> Dict[str, Any]:
        headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if self.session_id:
            headers["mcp-session-id"] = self.session_id
        payload: Dict[str, Any] = {"jsonrpc": "2.0", "method": method, "params": params}
        if request_id is not None:
            payload["id"] = request_id

        resp = self.session.post(self.config.base_url, json=payload, headers=headers, timeout=20)
        if "mcp-session-id" in resp.headers:
            self.session_id = resp.headers["mcp-session-id"]
        if resp.status_code != 200:
            return {"error": f"HTTP {resp.status_code}", "status": resp.status_code}
        event = self._parse_sse(resp.text)
        return event or {"error": "No event"}

    # Public API
    def initialize(self, client_name: str = "odoo-host", client_version: str = "1.0.0") -> Dict[str, Any]:
        return self._post(
            "initialize",
            {
                "protocolVersion": "2025-03-26",
                "capabilities": {"tools": {}, "resources": {}, "prompts": {}},
                "clientInfo": {"name": client_name, "version": client_version},
            },
            request_id=1,
        )

    def tools_list(self) -> Dict[str, Any]:
        return self._post("tools/list", {}, request_id=2)

    def tools_call(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        return self._post("tools/call", {"name": name, "arguments": arguments}, request_id=3)

    def resources_list(self) -> Dict[str, Any]:
        return self._post("resources/list", {}, request_id=4)

    def resources_read(self, uri: str) -> Dict[str, Any]:
        return self._post("resources/read", {"uri": uri}, request_id=5)

    def prompts_list(self) -> Dict[str, Any]:
        return self._post("prompts/list", {}, request_id=6)

    def prompts_get(self, name: str) -> Dict[str, Any]:
        return self._post("prompts/get", {"name": name}, request_id=7)

    def healthcheck(self) -> bool:
        """Basic health by initialize + tools/list."""
        init = self.initialize()
        if not init or "result" not in init:
            return False
        tools = self.tools_list()
        return bool(tools and "result" in tools)


