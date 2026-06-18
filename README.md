# Forge AI Agent

This project contains a simple local AI agent script that can run in the terminal using OpenAI or a mock fallback.

## Requirements

- Python 3.10+
- `openai`
- `python-dotenv`

## Setup

1. Open the folder in Visual Studio Code.
2. Create a virtual environment (recommended):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and add your API key:
   ```powershell
   copy .env.example .env
   ```
   Then edit `.env` and set your OpenAI key.

## Run the agent

In the VS Code terminal:

```powershell
python forge_agent.py
```

If you do not have an OpenAI key or if `openai` is not installed, the script will run in mock mode and still respond with simulated output.

## Notes

- The script is interactive: type a question and press Enter.
- Type `exit`, `quit`, or `bye` to end the session.
- If you want to configure project-specific context, edit `forge_agent.py` and add `agent.add_project_context(...)` before the loop.

## Optional VS Code Setup

For a better experience use these extensions:

- Python
- R (if you want to work with R scripts)
- Remote - SSH (for VM or remote connections)
- Docker / Dev Containers if you use containers

That makes this workspace ready to use for code development, R, and external tools.
