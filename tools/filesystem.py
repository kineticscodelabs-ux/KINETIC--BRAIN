import os
from pathlib import Path
from loguru import logger
from tools.registry import tool_registry
from core.types import ToolMetadata, CapabilityEnum, RiskLevel

# Base directory for the KINETIC-BRAIN workspace
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent

class FilesystemPolicy:
    """Enforces sandbox rules to prevent traversal attacks."""
    @staticmethod
    def is_safe(filepath: str) -> bool:
        try:
            path = Path(filepath).resolve()
            # Must be inside the workspace directory
            if not str(path).startswith(str(WORKSPACE_ROOT)):
                return False
            # Block system directories explicitly just in case
            if "System32" in str(path) or "Windows" in str(path):
                return False
            return True
        except Exception:
            return False

def read_file(filepath: str) -> str:
    if not FilesystemPolicy.is_safe(filepath):
        return "SECURITY ERROR: Path is outside the allowed sandbox."
    try:
        with open(Path(filepath).resolve(), 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error: {e}"

def write_file(filepath: str, content: str) -> str:
    if not FilesystemPolicy.is_safe(filepath):
        return "SECURITY ERROR: Path is outside the allowed sandbox."
    try:
        path = Path(filepath).resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return "File written successfully."
    except Exception as e:
        return f"Error: {e}"

def create_folder(filepath: str) -> str:
    if not FilesystemPolicy.is_safe(filepath): return "SECURITY ERROR"
    Path(filepath).resolve().mkdir(parents=True, exist_ok=True)
    return "Folder created successfully."

def delete_file(filepath: str) -> str:
    if not FilesystemPolicy.is_safe(filepath): return "SECURITY ERROR"
    Path(filepath).resolve().unlink(missing_ok=True)
    return "File deleted successfully."

def delete_folder(filepath: str) -> str:
    if not FilesystemPolicy.is_safe(filepath): return "SECURITY ERROR"
    import shutil
    shutil.rmtree(Path(filepath).resolve())
    return "Folder deleted successfully."

def move_item(source: str, destination: str) -> str:
    if not FilesystemPolicy.is_safe(source) or not FilesystemPolicy.is_safe(destination): return "SECURITY ERROR"
    import shutil
    shutil.move(Path(source).resolve(), Path(destination).resolve())
    return "Moved successfully."

def copy_item(source: str, destination: str) -> str:
    if not FilesystemPolicy.is_safe(source) or not FilesystemPolicy.is_safe(destination): return "SECURITY ERROR"
    import shutil
    src = Path(source).resolve()
    dst = Path(destination).resolve()
    if src.is_dir():
        shutil.copytree(src, dst)
    else:
        shutil.copy2(src, dst)
    return "Copied successfully."

def rename_item(filepath: str, new_name: str) -> str:
    if not FilesystemPolicy.is_safe(filepath): return "SECURITY ERROR"
    path = Path(filepath).resolve()
    new_path = path.parent / new_name
    if not FilesystemPolicy.is_safe(str(new_path)): return "SECURITY ERROR"
    path.rename(new_path)
    return "Renamed successfully."

def create_file(filepath: str) -> str:
    if not FilesystemPolicy.is_safe(filepath): return "SECURITY ERROR"
    Path(filepath).resolve().touch()
    return "File created successfully."

def append_file(filepath: str, content: str) -> str:
    if not FilesystemPolicy.is_safe(filepath): return "SECURITY ERROR"
    with open(Path(filepath).resolve(), 'a', encoding='utf-8') as f:
        f.write(content)
    return "Appended successfully."

def search_files(directory: str, pattern: str) -> str:
    if not FilesystemPolicy.is_safe(directory): return "SECURITY ERROR"
    results = list(Path(directory).resolve().rglob(pattern))
    return "\n".join([str(p) for p in results]) if results else "No files found."

def list_directory(directory: str) -> str:
    if not FilesystemPolicy.is_safe(directory): return "SECURITY ERROR"
    results = list(Path(directory).resolve().iterdir())
    return "\n".join([str(p.name) for p in results])

def exists(filepath: str) -> str:
    return str(Path(filepath).resolve().exists())

def stat(filepath: str) -> str:
    if not FilesystemPolicy.is_safe(filepath): return "SECURITY ERROR"
    return str(Path(filepath).resolve().stat())

# Register Metadata Tools
tools = [
    ("filesystem_read", "Reads a file.", {"filepath": "string"}, read_file, RiskLevel.LOW),
    ("filesystem_write", "Writes content to a file.", {"filepath": "string", "content": "string"}, write_file, RiskLevel.MEDIUM),
    ("filesystem_append", "Appends content to a file.", {"filepath": "string", "content": "string"}, append_file, RiskLevel.MEDIUM),
    ("filesystem_delete_file", "Deletes a file.", {"filepath": "string"}, delete_file, RiskLevel.CRITICAL),
    ("filesystem_create_folder", "Creates a folder.", {"filepath": "string"}, create_folder, RiskLevel.LOW),
    ("filesystem_delete_folder", "Deletes a folder recursively.", {"filepath": "string"}, delete_folder, RiskLevel.CRITICAL),
    ("filesystem_move", "Moves a file or folder.", {"source": "string", "destination": "string"}, move_item, RiskLevel.MEDIUM),
    ("filesystem_copy", "Copies a file or folder.", {"source": "string", "destination": "string"}, copy_item, RiskLevel.MEDIUM),
    ("filesystem_rename", "Renames a file or folder.", {"filepath": "string", "new_name": "string"}, rename_item, RiskLevel.MEDIUM),
    ("filesystem_search", "Searches for files matching a pattern.", {"directory": "string", "pattern": "string"}, search_files, RiskLevel.LOW),
    ("filesystem_list", "Lists directory contents.", {"directory": "string"}, list_directory, RiskLevel.LOW),
    ("filesystem_exists", "Checks if path exists.", {"filepath": "string"}, exists, RiskLevel.LOW),
    ("filesystem_stat", "Gets file stats.", {"filepath": "string"}, stat, RiskLevel.LOW),
]

for name, desc, schema, func, risk in tools:
    tool_registry.register_tool(
        ToolMetadata(
            name=name, description=desc, capability=CapabilityEnum.FILESYSTEM,
            risk_level=risk, input_schema=schema
        ), func
    )
