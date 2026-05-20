import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional


class MCPServer:
    def __init__(self, name: str, script_path: str, enabled: bool = True):
        self.name = name
        self.script_path = script_path
        self.enabled = enabled
        self._process: Optional[subprocess.Popen] = None

    def start(self):
        if self._process is not None:
            return
        self._process = subprocess.Popen(
            [sys.executable, self.script_path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    def stop(self):
        if self._process:
            self._process.terminate()
            self._process = None

    def call(self, action: str, params: dict[str, Any]) -> dict[str, Any]:
        if not self._process:
            self.start()

        request = json.dumps({"action": action, "params": params})
        self._process.stdin.write(request + "\n")
        self._process.stdin.flush()

        response = self._process.stdout.readline()
        return json.loads(response)


class MCPClient:
    def __init__(self, config_path: str = "config/settings.yaml"):
        import yaml

        with open(config_path, "r") as f:
            config = yaml.safe_load(f)

        self.servers: dict[str, MCPServer] = {}
        server_map = {
            "file_system": "src/mcp_servers/file_server.py",
            "sqlite": "src/mcp_servers/sqlite_server.py",
        }

        for name in config["mcp"]["enabled_servers"]:
            if name in server_map:
                script = Path(server_map[name])
                if script.exists():
                    self.servers[name] = MCPServer(name, str(script))

    def get_server(self, name: str) -> Optional[MCPServer]:
        return self.servers.get(name)

    def list_servers(self) -> list[str]:
        return [name for name, srv in self.servers.items() if srv.enabled]

    def call(self, server_name: str, action: str, params: dict) -> dict:
        server = self.get_server(server_name)
        if not server:
            return {"error": f"Server '{server_name}' not found"}
        return server.call(action, params)

    def shutdown_all(self):
        for server in self.servers.values():
            server.stop()
