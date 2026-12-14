from pathlib import Path

from . import calc, files, sheets

TOOLS = [
    {"name": "list_files", "description": "List project files under a subfolder.", "params": {"subdir": "str"}},
    {"name": "read_file", "description": "Read a text file (supports offset/limit).", "params": {"path": "str", "offset": "int", "limit": "int"}},
    {"name": "search_files", "description": "Regex search across text files.", "params": {"pattern": "str"}},
    {"name": "write_output", "description": "Write a deliverable file.", "params": {"name": "str", "content": "str"}},
    {"name": "calc", "description": "Evaluate an expression with units, e.g. '12 ft to m'.", "params": {"expr": "str"}},
    {"name": "read_sheet", "description": "Read an xlsx sheet as rows.", "params": {"path": "str", "sheet": "str"}},
]


def call_tool(name: str, args: dict, task_dir: Path, out_dir: Path) -> str:
    try:
        if name == "list_files":
            return files.list_files(task_dir, args.get("subdir", ""))
        if name == "read_file":
            return files.read_file(task_dir, args["path"], args.get("offset", 0), args.get("limit", 200))
        if name == "search_files":
            return files.search_files(task_dir, args["pattern"])
        if name == "write_output":
            return files.write_output(out_dir, args["name"], args["content"])
        if name == "calc":
            return calc.evaluate(args["expr"])
        if name == "read_sheet":
            return sheets.read_sheet(task_dir, args["path"], args.get("sheet"))
        return f"Unknown tool: {name}"
    except Exception as e:  # return errors to the model instead of crashing
        return f"Tool error: {e}"
