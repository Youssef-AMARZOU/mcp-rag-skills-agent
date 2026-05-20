import json
import sys
from pathlib import Path

ALLOWED_PATHS = [Path.cwd(), Path.cwd() / "data"]


def handle_read(params: dict) -> dict:
    path = Path(params["path"])
    if not any(path.resolve().is_relative_to(p) for p in ALLOWED_PATHS):
        return {"error": "Access denied: path not allowed"}
    if not path.exists():
        return {"error": "File not found"}
    content = path.read_text(encoding="utf-8")
    return {"content": content, "size": len(content)}


def handle_write(params: dict) -> dict:
    path = Path(params["path"])
    if not any(path.resolve().is_relative_to(p) for p in ALLOWED_PATHS):
        return {"error": "Access denied: path not allowed"}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(params["content"], encoding="utf-8")
    return {"success": True, "path": str(path)}


def handle_list(params: dict) -> dict:
    path = Path(params.get("path", "."))
    if not path.is_dir():
        return {"error": "Directory not found"}
    items = []
    for entry in path.iterdir():
        items.append({"name": entry.name, "type": "dir" if entry.is_dir() else "file"})
    return {"items": items}


def handle_search(params: dict) -> dict:
    path = Path(params.get("path", "."))
    pattern = params.get("pattern", "*")
    results = [str(p) for p in path.rglob(pattern)]
    return {"results": results}


ACTIONS = {
    "read": handle_read,
    "write": handle_write,
    "list": handle_list,
    "search": handle_search,
}


if __name__ == "__main__":
    for line in sys.stdin:
        try:
            request = json.loads(line.strip())
            action = request.get("action")
            params = request.get("params", {})

            handler = ACTIONS.get(action)
            if handler:
                response = handler(params)
            else:
                response = {"error": f"Unknown action: {action}"}
        except Exception as e:
            response = {"error": str(e)}

        sys.stdout.write(json.dumps(response) + "\n")
        sys.stdout.flush()
