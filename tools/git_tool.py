import subprocess
from pathlib import Path
from loguru import logger
from tools.registry import tool_registry
from core.types import ToolMetadata, CapabilityEnum, RiskLevel

def run_git_cmd(args: list, cwd: str) -> str:
    try:
        result = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        return f"Git Error: {e.stderr.strip()}"
    except Exception as e:
        return f"Error: {e}"

def git_init(directory: str) -> str:
    return run_git_cmd(["init"], cwd=directory)

def git_clone(repo_url: str, directory: str) -> str:
    return run_git_cmd(["clone", repo_url, directory], cwd=".")

def git_add(directory: str, files: str = ".") -> str:
    # If multiple files provided as string, split them, otherwise just use them
    file_list = files.split(",") if "," in files else [files]
    file_list = [f.strip() for f in file_list]
    return run_git_cmd(["add"] + file_list, cwd=directory)

def git_commit(directory: str, message: str) -> str:
    return run_git_cmd(["commit", "-m", message], cwd=directory)

def git_push(directory: str, remote: str = "origin", branch: str = "main") -> str:
    return run_git_cmd(["push", remote, branch], cwd=directory)

def git_pull(directory: str, remote: str = "origin", branch: str = "main") -> str:
    return run_git_cmd(["pull", remote, branch], cwd=directory)

def git_status(directory: str) -> str:
    return run_git_cmd(["status"], cwd=directory)

def git_branch(directory: str) -> str:
    return run_git_cmd(["branch"], cwd=directory)

def git_checkout(directory: str, branch_name: str, create: str = "false") -> str:
    args = ["checkout", "-b", branch_name] if create.lower() == "true" else ["checkout", branch_name]
    return run_git_cmd(args, cwd=directory)

git_tools = [
    ("git_init", "Initialize a git repository.", {"directory": "string"}, git_init, RiskLevel.MEDIUM),
    ("git_clone", "Clone a git repository.", {"repo_url": "string", "directory": "string"}, git_clone, RiskLevel.MEDIUM),
    ("git_add", "Add files to git staging.", {"directory": "string", "files": "string"}, git_add, RiskLevel.LOW),
    ("git_commit", "Commit staged files.", {"directory": "string", "message": "string"}, git_commit, RiskLevel.MEDIUM),
    ("git_push", "Push commits to remote.", {"directory": "string", "remote": "string", "branch": "string"}, git_push, RiskLevel.MEDIUM),
    ("git_pull", "Pull commits from remote.", {"directory": "string", "remote": "string", "branch": "string"}, git_pull, RiskLevel.LOW),
    ("git_status", "Check git status.", {"directory": "string"}, git_status, RiskLevel.LOW),
    ("git_branch", "List git branches.", {"directory": "string"}, git_branch, RiskLevel.LOW),
    ("git_checkout", "Checkout a git branch.", {"directory": "string", "branch_name": "string", "create": "string"}, git_checkout, RiskLevel.LOW),
]

for name, desc, schema, func, risk in git_tools:
    tool_registry.register_tool(
        ToolMetadata(
            name=name, description=desc, capability=CapabilityEnum.TERMINAL, # Fallback mapping
            risk_level=risk, input_schema=schema
        ), func
    )
