import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


GNS3_MODE = os.getenv(
    "GNS3_MODE",
    "mock"
).strip().lower()

if GNS3_MODE == "real":
    from GNS.gns3_client import get_projects, get_topology

elif GNS3_MODE == "mock":
    from GNS.mock_gns3 import get_projects, get_topology

else:
    raise ValueError(
        f"Invalid GNS3_MODE: {GNS3_MODE}. "
        "Use 'real' or 'mock'."
    )

print(f"GNS3 data source: {GNS3_MODE}")


MODEL = os.getenv("LLM_MODEL", "gpt-6-luna")
MAX_STEPS = 6


SYSTEM_PROMPT = f"""
You're an AI agent for GNS3 network management.

Current data source: {GNS3_MODE}.

Your job is to inspect GNS3 projects and analyze
their network topology using available Python tools.

Agent behavior:
1. Independently select tools based on user requests.
2. Analyze tool outputs before selecting the next action.
3. Don't follow a fixed tool execution sequence.
4. Use get_projects to find project IDs when needed.
5. Use get_topology to inspect network devices and links.
6. If a project does not exist, report this clearly.
7. Never invent network devices or project information.
8. Don't modify or delete any GNS3 projects.
9. Stop when the task is completed.

Data source rules:
- If the data source is 'real', the tools retrieve
  information from the real GNS3 REST API.
- If the data source is 'mock', the tools return
  simulated network data.
- Describe the data source accurately.
- Don't claim network connectivity was tested
  unless a connectivity test was actually performed.

Provide clear and concise answers.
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
