import ast
import sys
import traceback
from io import StringIO
from typing import Any


class SandboxError(Exception):
    pass


ALLOWED_MODULES = {
    "json", "math", "statistics", "random",
    "collections", "itertools", "functools",
    "datetime", "re", "string", "typing",
}

BLOCKED_NODES = {
    ast.Import: "import",
    ast.ImportFrom: "from ... import",
    ast.Call: "function calls to builtins",
}


def python_executor(code: str, timeout: int = 30) -> dict[str, Any]:
    try:
        tree = ast.parse(code)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                raise SandboxError("Import statements are not allowed")
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Attribute):
                    if node.func.attr in ("__import__", "exec", "eval", "compile", "open"):
                        raise SandboxError(f"Function '{node.func.attr}' is not allowed")

        local_vars = {"__builtins__": {}}
        safe_builtins = {
            "print": print,
            "len": len,
            "range": range,
            "int": int,
            "float": float,
            "str": str,
            "bool": bool,
            "list": list,
            "dict": dict,
            "tuple": tuple,
            "set": set,
            "min": min,
            "max": max,
            "sum": sum,
            "abs": abs,
            "round": round,
            "sorted": sorted,
            "enumerate": enumerate,
            "zip": zip,
            "map": map,
            "filter": filter,
            "any": any,
            "all": all,
            "isinstance": isinstance,
            "type": type,
            "True": True,
            "False": False,
            "None": None,
        }
        local_vars["__builtins__"] = safe_builtins

        old_stdout = sys.stdout
        sys.stdout = StringIO()

        try:
            exec(compile(tree, "<sandbox>", "exec"), local_vars)
            output = sys.stdout.getvalue()
        finally:
            sys.stdout = old_stdout

        result_vars = {
            k: v for k, v in local_vars.items()
            if not k.startswith("_") and k != "__builtins__"
        }

        return {
            "success": True,
            "output": output,
            "variables": {k: str(v)[:500] for k, v in result_vars.items()},
        }

    except SandboxError as e:
        return {"success": False, "error": f"Security error: {e}"}
    except SyntaxError as e:
        return {"success": False, "error": f"Syntax error: {e}"}
    except Exception as e:
        tb = traceback.format_exc()
        return {"success": False, "error": str(e), "traceback": tb}
