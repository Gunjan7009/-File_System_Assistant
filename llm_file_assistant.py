"""LLM integration for the GenAI Resume Assistant.

Connects the local file-system functions to a RapidRouter model through an
OpenAI-compatible Chat Completions API. The model can request tools; this
module validates the tool name, executes the matching local function, sends
the result back to the model, and returns the final assistant response.
"""

import json
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

from fs_tools import (
    read_file,
    list_files,
    write_file,
    search_in_file
)

# Standard Chat Completions tool schema required by Rapid Router / Gemma
tools = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a resume file and extract its text and metadata.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Path of the resume file inside the resumes directory."
                    }
                },
                "required": ["filepath"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List resume files in a directory, optionally filtered by extension.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "Directory containing resume files."
                    },
                    "extension": {
                        "type": ["string", "null"],
                        "description": "Optional extension such as .pdf, .txt or .docx. Use null for all files."
                    }
                },
                "required": ["directory", "extension"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content into a new or existing summary file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Destination path inside the summaries directory."
                    },
                    "content": {
                        "type": "string",
                        "description": "Content that should be written into the file."
                    }
                },
                "required": ["filepath", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_in_file",
            "description": "Search for a keyword in a resume and return matching text with surrounding context.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Path of the resume file inside the resumes directory."
                    },
                    "keyword": {
                        "type": "string",
                        "description": "Keyword to search for."
                    }
                },
                "required": ["filepath", "keyword"]
            }
        }
    }
]

available_functions = {
    "read_file": read_file,
    "list_files": list_files,
    "write_file": write_file,
    "search_in_file": search_in_file
}


def execute_tool(tool_name, arguments):
    """Execute the requested Python function."""
    function = available_functions.get(tool_name)
    if function is None:
        return {"success": False, "error": f"Unknown tool: {tool_name}"}
    return function(**arguments)


# Point the OpenAI client to Rapid Router
client = OpenAI(
    api_key=os.getenv("RAPIDROUTER_API_KEY"),
    base_url="https://rapidrouter.ai/api/v1"
)

MODEL = os.getenv("RAPIDROUTER_MODEL", "google/gemma-4-31b-it:free")


def run_assistant(user_query):
    """Send user query to Rapid Router, handle tool calls, and return the final response."""
    messages = [
        {
            "role": "system",
            "content": (
                "You are a resume file assistant. "
                "Use the provided tools to read, list, "
                "search and save resume files. "
                "Never claim a file operation succeeded "
                "unless its tool result confirms success. "
                "Only save files when the user requests it."
            )
        },
        {
            "role": "user",
            "content": user_query
        }
    ]

    while True:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        message = response.choices[0].message
        messages.append(message)

        if not message.tool_calls:
            return message.content

        for tool_call in message.tool_calls:
            tool_name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)

            # print(f"\nExecuting tool: {tool_name}")
            # print(f"Arguments: {arguments}")
            print(f"\r{' ' * 40}\rExecuting tool: {tool_name}")
            print(f"Arguments: {arguments}")
            # print(f"Tool result: {result}")

            try:
                result = execute_tool(tool_name, arguments)
            except Exception as error:
                result = {"success": False, "error": str(error)}

            print(f"Tool result: {result}")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result, ensure_ascii=False)
            })