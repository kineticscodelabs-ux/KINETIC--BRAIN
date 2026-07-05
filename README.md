# KINETIC-BRAIN AI Operating System

KINETIC-BRAIN is an advanced, autonomous AI Operating System built entirely with Python. It bridges the gap between Large Language Models (LLMs) and local machine capabilities via a deeply integrated native architecture.

## Core Architecture
- **Tool-First Execution**: Unlike traditional LLM wrappers that rely on generated Python scripts for system operations, KINETIC-BRAIN uses deterministic Native Tools (Filesystem, Browser, Git, Office) that parse JSON directly for extreme reliability and speed.
- **Workflow Engine (`workflows/engine.py`)**: A state-machine-driven backend that orchestrates the execution cycle. Includes an active State Revert Ledger for automatic Rollbacks on failure.
- **Security Guardian (`security/`)**: A strict interception layer that enforces permission boundaries via Rule Engines and prevents destructive actions without explicit user approval.
- **Agent Swarm**: Multi-agent orchestration featuring a Planner (for reasoning) and a Coder (for capability mapping).
- **Glassmorphic UI**: A stunning, premium Vite React Graphical User Interface acting as the system's terminal.

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js (for the Frontend)
- Ollama (running locally with `qwen2.5:3b` and `phi4-mini`)

### Installation
1. Install backend dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Install frontend dependencies:
   ```bash
   cd frontend
   npm install
   ```

### Running the OS
You need two separate terminal instances:
1. **API Server**:
   ```bash
   python api/server.py
   ```
2. **Frontend UI**:
   ```bash
   cd frontend
   npm run dev
   ```
Then navigate to `http://localhost:5173` in your browser.

---
*Built with logic, precision, and modern design standards.*
