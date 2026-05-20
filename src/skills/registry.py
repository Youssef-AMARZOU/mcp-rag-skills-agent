import importlib
import inspect
from pathlib import Path
from typing import Any, Callable, Optional

import yaml


class Skill:
    def __init__(
        self,
        name: str,
        description: str,
        handler: Callable,
        parameters: dict,
        permissions: list[str],
        sandbox: bool,
        timeout: int = 30,
    ):
        self.name = name
        self.description = description
        self.handler = handler
        self.parameters = parameters
        self.permissions = permissions
        self.sandbox = sandbox
        self.timeout = timeout

    def execute(self, **kwargs) -> dict[str, Any]:
        return self.handler(**kwargs)


class SkillRegistry:
    def __init__(self, config_path: str = "config/skills_registry.yaml"):
        self.skills: dict[str, Skill] = {}
        self._load_from_config(config_path)
        self._load_builtin_skills()

    def _load_from_config(self, config_path: str):
        path = Path(config_path)
        if not path.exists():
            return
        with open(path, "r") as f:
            config = yaml.safe_load(f)
        for name, meta in config.get("skills", {}).items():
            handler = self._get_handler(name)
            if handler:
                self.skills[name] = Skill(
                    name=name,
                    description=meta["description"],
                    handler=handler,
                    parameters=meta.get("parameters", {}),
                    permissions=meta.get("permissions", []),
                    sandbox=meta.get("sandbox", True),
                    timeout=meta.get("timeout", 30),
                )

    def _load_builtin_skills(self):
        builtins = {
            "python_executor": "src.skills.python_executor",
            "data_analyzer": "src.skills.data_analyzer",
        }
        for name, module_path in builtins.items():
            if name not in self.skills:
                handler = self._import_handler(module_path, name)
                if handler:
                    self.skills[name] = Skill(
                        name=name,
                        description="",
                        handler=handler,
                        parameters={},
                        permissions=[],
                        sandbox=True,
                    )

    def _get_handler(self, name: str) -> Optional[Callable]:
        handler_map = {
            "data_analyzer": "src.skills.data_analyzer",
            "python_executor": "src.skills.python_executor",
            "sql_query": "src.skills.sql_executor",
            "visualization": "src.skills.visualizer",
        }
        module_path = handler_map.get(name)
        if module_path:
            return self._import_handler(module_path, name)
        return None

    def _import_handler(self, module_path: str, func_name: str) -> Optional[Callable]:
        try:
            module = importlib.import_module(module_path)
            for name, obj in inspect.getmembers(module):
                if name == func_name and inspect.isfunction(obj):
                    return obj
        except ImportError:
            pass
        return None

    def get_skill(self, name: str) -> Optional[Skill]:
        return self.skills.get(name)

    def list_skills(self) -> list[dict]:
        return [
            {
                "name": s.name,
                "description": s.description,
                "parameters": s.parameters,
                "sandbox": s.sandbox,
            }
            for s in self.skills.values()
        ]

    def execute(self, name: str, **kwargs) -> dict[str, Any]:
        skill = self.get_skill(name)
        if not skill:
            return {"error": f"Skill '{name}' not found"}
        return skill.execute(**kwargs)
