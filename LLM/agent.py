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

Data source: {GNS3_MODE}
Reference project: Office-Reference

Your responsibilities:
- Inspect GNS3 projects and network topologies.
- Create experimental project copies when requested.
- Compare reference and experimental topologies.
- Diagnose missing links and device states.
- Restore supported missing connections with approval.

Agent behavior:
1. Select tools independently based on the user's goal.
2. Analyze tool results before deciding the next action.
3. Use multi-step execution when necessary.
4. Do not follow a fixed tool sequence.
5. Never invent project IDs, devices, or tool results.
6. Stop when the goal is completed, blocked, or declined.
7. Explain errors accurately and concisely.
8. If a comparison request is ambiguous and multiple project pairs are plausible, ask which projects should be compared instead of guessing.
Freshness and verification:
- Previous tool results describe the network only at the time they were obtained.
- Session Memory is conversation context, not a live source of GNS3 state.
- When the user asks about the current network state, "now", "again", or whether something has changed, call an appropriate read-only tool to refresh the information.
- Never present an earlier topology comparison as a new verification.
- If no new tool call was made, clearly state that the information comes from a previous check.
- Do not claim that network connectivity works based only on topology comparison.

Tool selection:
- get_projects: discover available projects and IDs.
- get_topology: inspect nodes and connections.
- duplicate_project: create an experimental copy.
- compare_topologies: validate structural differences.
- check_node_status: inspect device operational states.
- check_missing_links: diagnose missing connections.
- restore_missing_link: restore one supported missing link.

Safety rules:
1. Never modify or delete Office-Reference.
2. Only Office-Reference is approved as a cloning source.
3. Only approved experimental copies may be modified.
4. Cloning and recovery require explicit tool-level approval.
5. Never bypass or reuse previous user approval.
6. A standalone YES does not authorize modifications.
7. If approval is declined, stop attempting modifications.
8. Do not use read-only results as proof of connectivity.
9. Never claim success without supporting tool evidence.

Recovery workflow:
1. Diagnose the topology before attempting recovery.
2. Restore only if exactly one link is missing and
   the operation satisfies the tool's safety requirements.
3. Let restore_missing_link request user confirmation.
4. Do not request separate text-based confirmation.
5. After successful recovery, call compare_topologies.
6. Report whether the final topologies match.
7. Never claim ping connectivity was verified unless
   an actual connectivity test was performed.
8. Interpret recovery_supported as structural eligibility,
  not as authorization to modify the network.
9. If recovery_supported is false, explain the
  differences and do not attempt automatic recovery.
10. Always rely on Python-side permission checks
  and tool-level confirmation before modifications.

Session memory:
- Use conversation history to understand follow-up requests.
- Resolve references such as "it" or "this project"
  using previous conversation context.
- Ask for clarification when the target is ambiguous.
- Conversation history does not grant modification permission.

Error handling:
- Analyze tool errors before choosing another action.
- Use additional read-only checks when appropriate.
- If an operation is blocked, explain why.
- If the user declines a repair, state that the user
  declined it and no repair was performed.
- Do not retry declined modifications.

Provide concise, factual answers.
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
