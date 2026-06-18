import os
import json
from typing import Optional

# Optionally load .env for OPENAI_API_KEY
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

try:
    from openai import OpenAI
except Exception:
    # If openai package isn't installed yet, we'll handle it at runtime with a mock
    OpenAI = None

# ========================= CONFIG =========================

def _make_mock_client():
    from types import SimpleNamespace

    class MockCompletions:
        def create(self, model, messages, tools=None, tool_choice=None, temperature=0.0):
            last_user = ""
            for m in reversed(messages):
                if m.get("role") == "user":
                    last_user = m.get("content", "")
                    break

            msg = SimpleNamespace(content=f"[Simulated reply] {last_user}", tool_calls=[])
            return SimpleNamespace(choices=[SimpleNamespace(message=msg)])

    class MockChat:
        def __init__(self):
            self.completions = MockCompletions()

    class MockOpenAI:
        def __init__(self):
            self.chat = MockChat()

    return MockOpenAI()


def _make_client():
    api_key = os.getenv("OPENAI_API_KEY")

    # If openai package not available or no API key, use mock
    if not api_key or OpenAI is None:
        if OpenAI is None:
            note = "openai package not installed"
        else:
            note = "OPENAI_API_KEY not set"
        print(f"⚠️ OpenAI client unavailable ({note}); using MockOpenAI.")
        return _make_mock_client()

    # Create a real OpenAI client when api_key is present
    try:
        return OpenAI(
            api_key=api_key,
            base_url="https://api.openai.com/v1"
        )
    except Exception as e:
        print("⚠️ Failed to create OpenAI client; falling back to MockOpenAI.", e)
        from types import SimpleNamespace

        class MockCompletions:
            def create(self, model, messages, tools=None, tool_choice=None, temperature=0.0):
                last_user = ""
                for m in reversed(messages):
                    if m.get("role") == "user":
                        last_user = m.get("content", "")
                        break

                msg = SimpleNamespace(content=f"[Simulated reply: client error] {last_user}", tool_calls=[])
                return SimpleNamespace(choices=[SimpleNamespace(message=msg)])

        class MockChat:
            def __init__(self):
                self.completions = MockCompletions()

        class MockOpenAI:
            def __init__(self):
                self.chat = MockChat()

        return MockOpenAI()


client = _make_client()

MODEL = "gpt-4o"          # Best balance for coding + reasoning (use 4o or Claude 3.5/4 if possible)

class ForgeAgent:
    def __init__(self, user_name: str = "User"):
        self.user_name = user_name
        self.messages = [
            {"role": "system", "content": self._system_prompt()}
        ]
        self.project_context = ""   # Long-term memory

    def _system_prompt(self):
        return f"""You are **Forge**, a highly capable personal AI agent for {self.user_name}.
Core strengths:
1. Expert-level coding (writing, editing, debugging, refactoring)
2. Image generation & editing (using Grok Imagine or DALL-E style)
3. Creative problem solving

Always think step-by-step before acting.
You can use tools and ask for clarification when needed.
Keep responses clear, practical, and actionable."""

    def add_project_context(self, context: str):
        self.project_context = context
        print(f"✅ Project context updated.")

    def run(self, query: str, max_steps: int = 15):
        if self.project_context:
            query = f"[Project Context]: {self.project_context}\n\nUser request: {query}"

        self.messages.append({"role": "user", "content": query})
        print(f"\n🚀 Forge is thinking...")

        api_client = client
        for step in range(max_steps):
            try:
                response = api_client.chat.completions.create(
                    model=MODEL,
                    messages=self.messages,
                    tools=self._get_tools(),
                    tool_choice="auto",
                    temperature=0.65
                )
            except Exception as e:
                error_text = str(e)
                print(f"⚠️ OpenAI request failed: {error_text}")
                print("⚠️ Falling back to MockOpenAI for this session.")
                api_client = _make_mock_client()
                response = api_client.chat.completions.create(
                    model=MODEL,
                    messages=self.messages,
                    tools=self._get_tools(),
                    tool_choice="auto",
                    temperature=0.65
                )

            msg = response.choices[0].message
            self.messages.append(msg)

            if not getattr(msg, "tool_calls", None):
                print(f"\n**Forge**: {msg.content}")
                return msg.content

            # Execute tools
            for tool_call in msg.tool_calls:
                name = tool_call.function.name
                args = json.loads(tool_call.function.arguments)
                
                print(f"\n🔧 Using tool → {name}({args})")

                if name == "code_editor":
                    result = self._code_editor(args["task"], args.get("code", ""))
                elif name == "generate_image":
                    result = self._generate_image(args["prompt"])
                elif name == "edit_image":
                    result = self._edit_image(args["description"], args.get("image_id"))
                else:
                    result = "Tool executed (simulation)."

                self.messages.append({
                    "role": "tool",
                    "tool_call_id": getattr(tool_call, "id", ""),
                    "name": name,
                    "content": str(result)
                })

        return "Task completed or max steps reached."

    def _get_tools(self):
        return [
            {
                "type": "function",
                "function": {
                    "name": "code_editor",
                    "description": "Write, edit, debug, or explain code",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "task": {"type": "string", "description": "What to do with the code"},
                            "code": {"type": "string", "description": "Existing code (if any)"}
                        },
                        "required": ["task"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "generate_image",
                    "description": "Create a new image using Grok Imagine style",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "prompt": {"type": "string"}
                        },
                        "required": ["prompt"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "edit_image",
                    "description": "Modify an existing image",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "description": {"type": "string", "description": "What changes to make"},
                            "image_id": {"type": "string"}
                        },
                        "required": ["description"]
                    }
                }
            }
        ]

    # Tool implementations (you can connect real APIs here)
    def _code_editor(self, task: str, code: str = "") -> str:
        return f"[Code Tool] Task: {task}\nCode provided: {len(code)} characters.\n\nI can help you write/edit this in the next response."

    def _generate_image(self, prompt: str) -> str:
        return f"🖼️ Image generation requested: \"{prompt}\"\n(In real use, this would call Grok Imagine or DALL-E)"

    def _edit_image(self, description: str, image_id: Optional[str] = None) -> str:
        return f"✏️ Editing image: {description} (ID: {image_id or 'latest'})"

# ====================== START HERE ======================
if __name__ == "__main__":
    agent = ForgeAgent(user_name="YourName")
    
    # Optional: Set your project context once
    # agent.add_project_context("I am building a personal productivity web app with React and FastAPI.")
    
    print("=== Personal Forge Agent Ready ===\nType 'exit' to quit.\n")
    
    while True:
        user_input = input("\nYou: ")
        if user_input.lower() in ["exit", "quit", "bye"]:
            break
        agent.run(user_input)