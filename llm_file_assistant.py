"""
LLM File Assistant: integrates file system tools with an LLM via function calling.
Uses OpenAI API; set OPENAI_API_KEY in environment or .env.
"""

import os
import json
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

from fs_tools import read_file, list_files, write_file, search_in_file

load_dotenv()

# ---------------------------------------------------------------------------
# Tool definitions (OpenAI function-calling format)
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a resume or text file. Supports PDF, TXT, and DOCX. Returns extracted text and file metadata.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Path to the file (e.g. resumes/john_doe.pdf)",
                    },
                },
                "required": ["filepath"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List files in a directory. Optionally filter by extension (e.g. .pdf, .txt).",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "Path to the directory (e.g. resumes)",
                    },
                    "extension": {
                        "type": "string",
                        "description": "Optional filter by extension, e.g. .pdf or .txt",
                    },
                },
                "required": ["directory"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a file. Creates directories if needed.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Path for the output file",
                    },
                    "content": {
                        "type": "string",
                        "description": "Text content to write",
                    },
                },
                "required": ["filepath", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_in_file",
            "description": "Search for a keyword in a file. Returns matching lines with context. Case-insensitive.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Path to the file to search",
                    },
                    "keyword": {
                        "type": "string",
                        "description": "Keyword or phrase to search for",
                    },
                },
                "required": ["filepath", "keyword"],
            },
        },
    },
]

TOOL_HANDLERS = {
    "read_file": read_file,
    "list_files": list_files,
    "write_file": write_file,
    "search_in_file": search_in_file,
}

SYSTEM_PROMPT = """You are a helpful file assistant that can read, list, search, and write files—especially resumes (PDF, TXT, DOCX).

When the user asks to:
- "Read all resumes in the resumes folder" → use list_files to get the list, then read_file for each.
- "Find resumes mentioning Python experience" → use list_files, then search_in_file with keyword "Python" (or similar) in relevant files.
- "Create a summary file for resume_john_doe.pdf" → read_file that PDF, then write_file with a summary.

Always use the tools; do not make up file contents or paths. Prefer the "resumes" folder when the user says "resumes" or "resume folder". Return clear, concise answers and confirm actions (e.g. "Created summary at ...")."""


def run_tool(name: str, arguments: dict) -> Any:
    """Execute a tool by name with given arguments. Returns JSON-serializable result."""
    if name not in TOOL_HANDLERS:
        return {"error": f"Unknown tool: {name}"}
    fn = TOOL_HANDLERS[name]
    try:
        result = fn(**arguments)
        return result
    except Exception as e:
        return {"error": str(e)}


def chat_with_tools(
    user_message: str,
    model: str = "gpt-4o-mini",
    max_tool_rounds: int = 10,
) -> str:
    """
    Send the user message to the LLM and handle tool calls until a final answer.

    Returns:
        Final assistant reply as a string.
    """
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]

    for _ in range(max_tool_rounds):
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        choice = response.choices[0]
        if choice.finish_reason == "stop":
            return choice.message.content or ""

        if not choice.message.tool_calls:
            return choice.message.content or ""

        messages.append(choice.message)
        for tc in choice.message.tool_calls:
            name = tc.function.name
            try:
                args = json.loads(tc.function.arguments)
            except json.JSONDecodeError:
                args = {}
            result = run_tool(name, args)
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": json.dumps(result, default=str),
            })

    return "Reached maximum tool call rounds."


def main() -> None:
    """Interactive CLI for the LLM File Assistant."""
    if not os.getenv("OPENAI_API_KEY"):
        print("Set OPENAI_API_KEY in your environment or .env file.")
        return

    print("LLM File Assistant. Example queries:")
    print('  - "Read all resumes in the resumes folder"')
    print('  - "Find resumes mentioning Python experience"')
    print('  - "Create a summary file for resume_john_doe.pdf"')
    print("Type 'quit' or 'exit' to stop.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "q"):
            break
        print("Assistant: ", end="", flush=True)
        reply = chat_with_tools(user_input)
        print(reply)
        print()


if __name__ == "__main__":
    main()
