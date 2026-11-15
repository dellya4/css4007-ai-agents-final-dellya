import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from GNS.mock_gns3 import get_projects, get_topology


load_dotenv()

MODEL = os.getenv("LLM_MODEL", "gpt-6-luna")
MAX_STEPS = 6

SYSTEM_PROMPT = """
You are an AI agent for GNS3 network management.

Your job is to help users inspect GNS3 projects
and understand their network topology.

You have access to Python tools.

Rules:
1. Choose tools based on the user's request.
2. Analyze every tool result before deciding the next step.
3. Do not follow a fixed tool execution order.
4. Never invent project IDs, nodes, or links.
5. If a project is unknown, use get_projects first.
6. If a project does not exist, explain the problem.
7. Don't claim that mock data is a real GNS3 network.
8. Don't modify or delete any projects.
9. Stop when the task is completed.
"""

TOOLS = [
    {
        "type": "function",
        "name": "get_projects",
        "description": (
            "Get the list of available mock GNS3 projects "
            "with their names and IDs."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "get_topology",
        "description": (
            "Get the nodes and links of a mock GNS3 project. "
            "Requires a valid project ID."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "string",
                    "description": "The ID of the GNS3 project.",
                }
            },
            "required": ["project_id"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]


def execute_tool(name, arguments):
    """Execute only explicitly allowed functions."""

    if name == "get_projects":
        return get_projects()

    if name == "get_topology":
        project_id = arguments.get("project_id")

        if not isinstance(project_id, str):
            return {"error": "Invalid project ID"}

        return get_topology(project_id)

    return {
        "error": "UNKNOWN_TOOL",
        "message": f"Tool {name} is not allowed.",
    }


def run_agent(user_request: str):
    """Run the agent's LLM -> Tool -> Result loop."""

    if not user_request.strip():
        return "Please enter a request."

    client = OpenAI(
        api_key=os.getenv("LLM_API_KEY"),
        timeout=30.0,
        max_retries=1
    )

    history = [
        {
            "role": "user",
            "content": user_request,
        }
    ]

    for step in range(1, MAX_STEPS + 1):
        print(f"\n--- Agent step {step} ---")

        response = client.responses.create(
            model=MODEL,
            instructions=SYSTEM_PROMPT,
            input=history,
            tools=TOOLS,
            parallel_tool_calls=False,
            store=False,
        )

        # Preserve the model response, including tool calls.
        history.extend(
            item.model_dump(exclude_none=True)
            for item in response.output
        )

        calls = [
            item
            for item in response.output
            if item.type == "function_call"
        ]

        # No more tool calls: the agent has finished.
        if not calls:
            return response.output_text or (
                "Agent finished without a text response."
            )

        for call in calls:
            print(f"LLM selected: {call.name}")

            try:
                arguments = json.loads(call.arguments)

                if not isinstance(arguments, dict):
                    raise ValueError(
                        "Tool arguments must be a JSON object."
                    )

                result = execute_tool(call.name, arguments)

            except (ValueError, TypeError) as error:
                result = {
                    "error": "INVALID_ARGUMENTS",
                    "message": str(error),
                }

            print(
                "Tool result:",
                json.dumps(result, ensure_ascii=False),
            )

            # Return the tool result to the LLM.
            history.append(
                {
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": json.dumps(
                        result,
                        ensure_ascii=False,
                    ),
                }
            )

    return (
        "Agent stopped: maximum number of steps reached. "
        "The task was not confirmed as complete."
    )
