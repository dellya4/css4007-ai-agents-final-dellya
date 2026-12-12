import json
import os
import time


import requests
from dotenv import load_dotenv
from openai import OpenAI

from GNS.topology_validation import compare_topologies
from GNS.network_diagnostics import check_node_status
from GNS.network_diagnostics import check_missing_links
from LLM.session_memory import SessionMemory
from LLM.execution_logger import ExecutionLogger
from LLM.task_tracking import TaskTracker

load_dotenv()

MODEL = os.getenv("LLM_MODEL")
API_KEY = os.getenv("LLM_API_KEY")

GNS3_MODE = os.getenv(
    "GNS3_MODE", "mock"
).strip().lower()

MAX_STEPS = 8

if GNS3_MODE == "real":
    from GNS.gns3_client import (
        get_projects,
        get_topology,
        duplicate_project,
        restore_missing_link,
    )

elif GNS3_MODE == "mock":
    from GNS.mock_gns3 import (
        get_projects,
        get_topology,
        duplicate_project,
        restore_missing_link,
    )

else:
    raise ValueError(
        "GNS3_MODE must be 'mock' or 'real'."
    )

print(f"GNS3 data source: {GNS3_MODE}")

SYSTEM_PROMPT = f"""
You are an AI agent for GNS3 network management.

Current data source: {GNS3_MODE}.

You can inspect GNS3 projects, create experimental
copies, and compare network topologies.

Agent rules:
1. Select tools independently based on user requests.
2. Analyze each tool result before deciding the next step.
3. Do not use a fixed tool execution sequence.
4. Use get_projects when you need a project ID.
5. Use get_topology to inspect devices and connections.
6. Use duplicate_project only if the user explicitly
   requests an experimental copy.
7. After successful cloning, compare topologies if
   the user requested validation.
8. Never invent project IDs, devices, or results.
9. Do not modify or delete reference projects.
10. Do not claim that connectivity was tested unless
    a real connectivity test was performed.
11. If a tool returns an error, analyze it and decide
    whether another read-only check is helpful.
12. Never claim cloning succeeded without tool evidence.
13. Stop when the user goal is completed or blocked.
14. If a tool returns REPAIR_DECLINED, clearly state
  that the user declined the repair.
15. Don't describe a user-declined operation as a
  system failure.
16. If no repair was performed, state that the
  experimental network remains unchanged.

The reference project is Office-Reference.
Only this reference is approved for cloning.

Creating a copy requires user confirmation.
Never bypass a rejected confirmation.

Real mode uses the actual GNS3 REST API.
Mock mode uses simulated data.

Provide concise, factual answers

Approval and recovery behavior:
- If the user explicitly requests a repair after approval,
  select restore_missing_link once diagnostics confirm
  that exactly one connection is missing.
- The restore_missing_link tool handles user confirmation.
- Don't ask for confirmation in a final text response
  when a confirmation-enabled tool is available.
- Never interpret a plain YES in a new request as
  authorization to modify a network.
- If confirmation is declined, don't retry the repair.

Network diagnostics rules:
- Use check_node_status when device health or
  operational status needs to be inspected.
- Use check_missing_links to diagnose connection
  differences between a reference and a copy.
- Analyze diagnostic outputs before proposing actions.
- A stopped node doesn't prove a missing connection.
- Don't claim ping connectivity was verified
  from topology data alone.
- Diagnostic tools are read-only.
- Don't repair network problems unless an approved
  repair tool is explicitly available.


Network recovery rules:
- Diagnose the network before proposing a repair.
- Use restore_missing_link only for approved experimental copies.
- Never repair the reference network.
- Never bypass user confirmation.
- If repair is declined, stop attempting modifications.
- After a successful repair, independently call
  compare_topologies to verify the final state.
- Report whether the final topology matches the reference.
- Don't claim ping connectivity was tested from a link repair.
- Stop and explain the problem if the repair is blocked.

Session memory rules:
- Use previous conversation context to understand
  follow-up requests and references to projects.
- Resolve phrases such as "this project", "the copy",
  or "it" using the available conversation history.
- Don't invent missing project information.
- If several projects match the user's request,
  ask for clarification.
- Previous conversation context does not grant
  permission to modify network infrastructure.
- Every cloning and recovery operation must use
  its own tool-level confirmation.
- A previous YES is not authorization for
  future network modifications.

"""

TOOLS = [
    {
        "type": "function",
        "name": "get_projects",
        "description": "List available GNS3 projects and IDs.",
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
            "Retrieve nodes and network links for "
            "a project by its ID."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "string"
                }
            },
            "required": ["project_id"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "duplicate_project",
        "description": (
            "Create a new experimental copy of "
            "Office-Reference. Requires confirmation. "
            "Never use for other source projects."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "string",
                    "description": "Reference project ID."
                },
                "new_name": {
                    "type": "string",
                    "description": "Name for the new copy."
                }
            },
            "required": ["project_id", "new_name"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "compare_topologies",
        "description": (
            "Compare the nodes and links of two "
            "GNS3 projects. Returns topology differences."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "source_id": {
                    "type": "string"
                },
                "copy_id": {
                    "type": "string"
                }
            },
            "required": ["source_id", "copy_id"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "check_node_status",
        "description": (
            "Inspect device status in a GNS3 project. "
            "Read-only. Reports stopped and unknown nodes."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "project_id": {
                    "type": "string"
                }
            },
            "required": ["project_id"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "check_missing_links",
        "description": (
            "Diagnose missing network connections "
            "between a reference project and its copy. "
            "Read-only; does not repair any links."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "source_id": {
                    "type": "string"
                },
                "copy_id": {
                    "type": "string"
                }
            },
            "required": ["source_id", "copy_id"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "restore_missing_link",
        "description": (
            "Restore exactly one missing Ethernet connection "
            "in an approved experimental GNS3 copy. "
            "Use only after diagnosing the difference. "
            "Requires explicit user confirmation."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "source_id": {
                    "type": "string",
                    "description": "Reference project ID."
                },
                "copy_id": {
                    "type": "string",
                    "description": "Experimental copy ID."
                }
            },
            "required": ["source_id", "copy_id"],
            "additionalProperties": False,
        },
        "strict": True,
    },

]


def execute_tool(name, arguments, state=None):
    """Execute only approved tools."""

    if state is None:
        state = {
            "clone_attempted": False,
            "repair_attempted": False
        }

    try:
        if name == "get_projects":
            return get_projects()

        if name == "get_topology":
            project_id = arguments.get("project_id")

            if not isinstance(project_id, str):
                return {"error": "INVALID_PROJECT_ID"}

            return get_topology(project_id)

        if name == "duplicate_project":
            if state.get("clone_attempted"):
                return {
                    "error": "CLONE_LIMIT_REACHED",
                    "message": (
                        "Only one cloning attempt "
                        "is allowed per user request."
                    )
                }

            project_id = arguments.get("project_id")
            new_name = arguments.get("new_name")

            if not isinstance(project_id, str):
                return {"error": "INVALID_PROJECT_ID"}

            if not isinstance(new_name, str):
                return {"error": "INVALID_PROJECT_NAME"}

            # Verify the reference before requesting approval
            projects = get_projects()["projects"]

            source = next(
                (
                    p for p in projects
                    if p["project_id"] == project_id
                ),
                None
            )

            if source is None:
                return {"error": "PROJECT_NOT_FOUND"}

            if source["name"] != "Office-Reference":
                return {"error": "SOURCE_NOT_ALLOWED"}

            if not new_name.strip().startswith("Office-"):
                return {
                    "error": "INVALID_COPY_NAME",
                    "message": (
                        "Experimental project names "
                        "must start with Office-."
                    )
                }

            # Reserve the cloning attempt before confirmation.
            # This prevents repeated confirmation prompts
            # during the same agent request.
            state["clone_attempted"] = True

            print(
                f"\nApproval required: create "
                f"'{new_name}' from '{source['name']}'?"
            )

            approval = input(
                "Type YES to approve: "
            ).strip()

            if approval != "YES":
                return {
                    "error": "CONFIRMATION_DECLINED",
                    "message": "User did not approve cloning."
                }

            return duplicate_project(project_id, new_name)

        if name == "compare_topologies":
            source_id = arguments.get("source_id")
            copy_id = arguments.get("copy_id")

            if not (
                    isinstance(source_id, str)
                    and isinstance(copy_id, str)
            ):
                return {"error": "INVALID_PROJECT_ID"}

            return compare_topologies(
                source_id,
                copy_id,
                get_topology
            )

        if name == "check_node_status":
            project_id = arguments.get("project_id")

            if not isinstance(project_id, str):
                return {"error": "INVALID_PROJECT_ID"}

            return check_node_status(
                project_id,
                get_topology
            )

        if name == "check_missing_links":
            source_id = arguments.get("source_id")
            copy_id = arguments.get("copy_id")

            if not (
                    isinstance(source_id, str)
                    and isinstance(copy_id, str)
            ):
                return {"error": "INVALID_PROJECT_ID"}

            return check_missing_links(
                source_id,
                copy_id,
                get_topology
            )

        if name == "restore_missing_link":
            if state.get("repair_attempted"):
                return {
                    "error": "REPAIR_LIMIT_REACHED",
                    "message": "Only one repair attempt per request."
                }

            source_id = arguments.get("source_id")
            copy_id = arguments.get("copy_id")

            if not (
                    isinstance(source_id, str)
                    and isinstance(copy_id, str)
            ):
                return {"error": "INVALID_PROJECT_ID"}

            if source_id == copy_id:
                return {"error": "SAME_PROJECT"}

            # Preflight checks before asking for approval.
            projects = {
                p["project_id"]: p["name"]
                for p in get_projects()["projects"]
            }

            if projects.get(source_id) != "Office-Reference":
                return {"error": "INVALID_REFERENCE"}

            if copy_id not in projects:
                return {"error": "PROJECT_NOT_FOUND"}

            if projects[copy_id] == "Office-Reference":
                return {"error": "REFERENCE_PROTECTED"}

            diagnostics = check_missing_links(
                source_id, copy_id, get_topology
            )

            if "error" in diagnostics:
                return diagnostics

            if not diagnostics["repair_needed"]:
                return {
                    "error": "NO_REPAIR_NEEDED",
                    "message": "No missing links were found."
                }

            if (
                    diagnostics["missing_links_count"] != 1
                    or len(diagnostics["missing_links"]) != 1
                    or diagnostics["missing_nodes"]
                    or diagnostics["extra_nodes"]
                    or diagnostics["extra_links"]
            ):
                return {"error": "UNSUPPORTED_RECOVERY"}

            link = diagnostics["missing_links"][0]

            print(
                "\nRepair approval required:\n"
                f"Project: {projects[copy_id]} ({copy_id})\n"
                f"Restore: {link['source']}:{link['source_port']} "
                f"<-> {link['target']}:{link['target_port']}"
            )

            state["repair_attempted"] = True

            approval = input(
                "Type YES to approve repair: "
            ).strip()

            if approval != "YES":
                return {
                    "error": "REPAIR_DECLINED",
                    "message": "User declined the repair."
                }

            return restore_missing_link(source_id, copy_id)

        return {
            "error": "UNKNOWN_TOOL",
            "message": f"Tool '{name}' is not allowed."
        }

    except requests.exceptions.RequestException as error:
        return {
            "error": "GNS3_API_ERROR",
            "message": str(error)
        }

    except (KeyError, TypeError, ValueError) as error:
        return {
            "error": "TOOL_EXECUTION_ERROR",
            "message": str(error)
        }


def run_agent(
    user_request: str,
    memory: SessionMemory | None = None
):
    if not user_request.strip():
        return "Please enter a request."

    if not API_KEY:
        return "LLM_API_KEY is not configured."

    if memory is None:
        memory = SessionMemory()

    logger = ExecutionLogger()

    run_id = logger.start_run(GNS3_MODE)

    tracker = TaskTracker()

    print(f"\nRun ID: {run_id}")

    client = OpenAI(
        api_key=API_KEY,
        timeout=30.0,
        max_retries=1
    )

    memory.add_user_message(user_request)

    history = memory.get_history()

    # State is shared across the steps of one request
    state = {
        "clone_attempted": False,
        "repair_attempted": False
    }

    try:
        for step in range(1, MAX_STEPS + 1):
            print(f"\n--- Agent step {step} ---")

            response = client.responses.create(
                model=MODEL,
                instructions=SYSTEM_PROMPT,
                input=history,
                tools=TOOLS,
                parallel_tool_calls=False,
                store=False
            )

            output_items = [
                item.model_dump(exclude_none=True)
                for item in response.output
            ]

            history.extend(output_items)

            memory.add_tool_items(output_items)

            calls = [
                item for item in response.output
                if item.type == "function_call"
            ]

            if not calls:
                final_status = tracker.complete()

                logger.finish_run(
                    run_id,
                    status=final_status,
                    error_code=tracker.get_error_code()
                )

                print(
                    f"Task status: {final_status.upper()}"
                )

                return (
                        response.output_text
                        or "Agent finished without a text response."
                )

            for call in calls:

                print(f"LLM selected: {call.name}")

                started = time.perf_counter()

                try:
                    arguments = json.loads(call.arguments)

                    if not isinstance(arguments, dict):
                        raise ValueError(
                            "Tool arguments must be a JSON object."
                        )

                    result = execute_tool(
                        call.name,
                        arguments,
                        state
                    )

                except (ValueError, TypeError) as error:
                    result = {
                        "error": "INVALID_ARGUMENTS"
                    }

                except Exception:
                    result = {
                        "error": "TOOL_EXECUTION_FAILED"
                    }

                duration_ms = (
                                      time.perf_counter() - started
                              ) * 1000

                logger.log_tool(
                    run_id=run_id,
                    step=step,
                    tool_name=call.name,
                    result=result,
                    duration_ms=duration_ms
                )

                tracker.record_tool_result(result)

                print(
                    "Tool result:",
                    json.dumps(result, ensure_ascii=False)
                )

                tool_output = {
                    "type": "function_call_output",
                    "call_id": call.call_id,
                    "output": json.dumps(
                        result,
                        ensure_ascii=False
                    )
                }

                history.append(tool_output)

                memory.add_tool_items([tool_output])


    except Exception:

        tracker.fail("AGENT_EXECUTION_FAILED")

        logger.finish_run(
            run_id,
            status=tracker.get_status(),
            error_code=tracker.get_error_code()
        )

        raise

    tracker.fail("MAX_STEPS_REACHED")

    logger.finish_run(
        run_id,
        status=tracker.get_status(),
        error_code=tracker.get_error_code()
    )

    print(
        f"Task status: {tracker.get_status().upper()}"
    )

    return (
        "Agent stopped: maximum number of steps "
        "reached. Task completion was not verified."
    )
