# Week 15 — Agent Memory, Execution Logging and Task Tracking

## Overview

During Week 15, I improved my AI-Powered GNS3 Network Agent by implementing Session Memory, SQLite Execution Logging, Task Tracking, and automatic Markdown Report Generation.

The main goal was to make the agent more reliable, easier to monitor, and better prepared for future evaluation.

Before Week 15, the agent could interact with GNS3, inspect projects, compare network topologies, diagnose missing connections, and restore missing links after user approval.

However, it did not remember previous user requests between separate interactions. Also, execution information was mainly displayed in the terminal.

During this week, I addressed these limitations by adding conversation memory and a persistent execution history.

## Completed Work

I implemented the following features:

- Session Memory for multi-turn conversations.
- Conversation reset functionality.
- SQLite execution logging.
- Unique execution identifiers (`run_id`).
- Tool execution history.
- Execution time measurement.
- Task status tracking.
- Automatic Markdown report generation.
- Execution history viewing.
- Automated tests for new components.

The implementation supports both Mock Mode and Real GNS3 Mode.

## Important Commits

Week 15 development was organized into four commits:

1. `feat: implement CLI session memory` — conversation context and the `reset` command.
2. `feat: add structured agent execution logging` — SQLite run history and tool-event metadata.
3. `feat: implement task tracking and execution reports` — task outcomes and Markdown report generation.
4. `docs: add Week 15 evaluation evidence and documentation` — weekly report and screenshots.

These are the planned commit descriptions for the Week 15 work; the Git history is the authoritative record of the actual commit hashes and messages.

## Current Functionality

By the end of Week 15, the agent could discover projects, inspect GNS3 topologies, create approved experimental copies, compare topologies, diagnose missing links and device statuses, and restore one supported missing link after explicit approval. It supported both real and mock GNS3 environments. Week 15 added conversation context within a CLI session, SQLite execution traces with unique run IDs, task statuses (`running`, `completed`, `failed`, `cancelled`), and Markdown reports based on stored execution metadata. Safety checks for modifying reference networks remained in Python rather than depending only on the LLM instructions.

## Implementation

### Session Memory

I created `LLM/session_memory.py`.

The SessionMemory class stores conversation history during one CLI session.

The memory contains:

- User messages.
- Assistant responses.
- Tool calls.
- Tool results.

This allows the agent to understand follow-up questions without requiring the user to repeat project names.

For example, after inspecting the topology of Test-Lab, the user can ask how many devices "it" contains.

The agent uses information from the previous interaction to understand that "it" refers to Test-Lab.

I also implemented the `reset` command.

This command clears the current conversation history.

However, resetting conversation memory does not remove system instructions or information that the agent can obtain through its tools.

The current implementation stores conversation memory in RAM. It does not preserve conversation history after restarting the application.

### SQLite Execution Logging

I created `LLM/execution_logger.py`.

The ExecutionLogger class stores execution metadata in a local SQLite database.

Each agent request receives a unique `run_id`.

The database contains two tables.

**runs**

This table stores:

- Run identifier.
- GNS3 execution mode.
- Execution status.
- Start time.
- Finish time.
- Number of tool calls.
- Error code, if applicable.

**tool_events**

This table stores:

- Run identifier.
- Agent step.
- Tool name.
- Tool execution status.
- Execution duration.
- Timestamp.
- Selected result metadata.

The logger does not intentionally store API credentials, passwords, or complete tool responses.

Execution records remain available after the application is closed.

### Task Tracking

I created `LLM/task_tracking.py`.

The TaskTracker class manages execution states.

The supported states are:

- RUNNING
- COMPLETED
- FAILED
- CANCELLED.

A successful execution can finish with COMPLETED.

A tool error can mark the task as FAILED.

If the user declines a protected operation, the task can be marked as CANCELLED.

Task tracking is connected to the agent execution loop.

This makes it possible to distinguish between different execution outcomes.

The current implementation determines task status from recorded execution events. It does not independently verify whether every user goal was achieved.

### Report Generation

I created `LLM/report_generator.py`.

This module reads execution records from SQLite and generates Markdown reports.

A report includes:

- Run ID.
- Execution mode.
- Final status.
- Start and finish times.
- Total duration.
- Number of tool calls.
- Tool execution sequence.
- Tool execution durations.
- Error information, if available.

Reports can be generated using:

```bash
python -m LLM.report_generator --run-id RUN_ID
```

Previous executions can be viewed using:

```bash
python -m LLM.report_generator --list
```

Generated reports are stored in `reports/generated/`.

The reports describe recorded agent activity. They do not independently verify physical network connectivity or cybersecurity.

## Experiments

### Experiment 1 — Session Memory in Mock Mode

**Objective:** Verify that the agent remembers information from previous user messages.

**Procedure:**

1. Started the application in Mock Mode.
2. Requested the topology of Test-Lab.
3. Asked a follow-up question without repeating the project name.
4. Checked whether the agent correctly understood the reference.

**First Request:**

```text
You: Show the topology of Test-Lab.
```

The agent selected two tools:

```text
LLM selected: get_projects
LLM selected: get_topology
```

The `get_topology` tool returned:

```json
{
  "project_id": "lab-002",
  "topology": {
    "nodes": [
      {
        "node_id": "pc3",
        "name": "Lab-PC",
        "type": "vpcs"
      },
      {
        "node_id": "sw2",
        "name": "Lab-Switch",
        "type": "ethernet_switch"
      }
    ],
    "links": [
      {
        "source": "pc3",
        "target": "sw2"
      }
    ]
  }
}
```

The agent correctly identified the topology:

```text
Test-Lab topology

Devices:
- Lab-PC (VPCS)
- Lab-Switch (Ethernet switch)

Connection:
- Lab-PC ↔ Lab-Switch
```

The first execution finished with:

```text
Run ID: feea029a-bbc1-4240-8ef1-b111d4629116
Task status: COMPLETED
```

**Follow-up Request:**

```text
You: How many devices does it contain?
```

The agent responded:

```text
Test-Lab contains 2 devices.
```

The second execution was:

```text
Run ID: 3c063e07-e5ad-4c0e-9e5c-5777bab4b54b
Task status: COMPLETED
```

**Result: PASSED**

The agent correctly understood that "it" referred to Test-Lab.

It answered using information from the previous interaction.

No additional GNS3 tools were called during the follow-up request.

This demonstrated successful multi-turn conversation memory.

**Evidence:**

![Session Memory](images/week-15/01-session-memory.jpg)

### Experiment 2 — Conversation Memory Reset

**Objective:** Verify that the conversation history can be cleared using the `reset` command.

**Procedure:**

1. Continued the Mock Mode conversation from Experiment 1.
2. Entered the `reset` command.
3. Asked the agent to identify the project mentioned before the reset.
4. Checked whether the agent still remembered the previous user request.

**Reset Command:**

```text
You: reset

Conversation memory cleared.
```

**Follow-up Request:**

```text
You: What was the exact name of the project I asked about before?
```

The execution received:

```text
Run ID: e6700fa9-0235-4b09-aa6b-7909eccb1dce
Task status: COMPLETED
```

The agent responded:

```text
The available context names the project as Office-Reference.
I don't see an earlier request from you in this conversation.
```

**Result: PASSED**

Before the reset, the user had asked about Test-Lab.

After the reset, the agent no longer referred to that earlier request.

Instead, it mentioned Office-Reference, a project known from the application's system context.

The agent also stated that it could not see an earlier user request in the current conversation.

This behavior is consistent with the intended memory reset functionality.

The experiment demonstrates an important distinction between conversation memory and system instructions.

The `reset` command clears the stored conversation history, but it does not remove system instructions or prevent the agent from using available tools.

The successful reset behavior is also supported by automated unit tests.

**Evidence:**

![Memory Reset](images/week-15/02-memory-reset.jpg)

### Experiment 3 — Session Memory in Real GNS3 Mode

**Objective:** Verify that Session Memory works when the agent interacts with real GNS3 projects.

**Procedure:**

1. Started the application in Real Mode.
2. Requested the topology of Office-Test.
3. Asked the agent to compare "it" with the reference network.
4. Observed tool selection and the final comparison result.

**First Request:**

```text
You: Show the topology of Office-Test.
```

The agent retrieved the real network topology using the GNS3 REST API.

The project contained:

- Switch1.
- PC1.
- PC2.

The topology included two connections:

- Switch1 port 0 ↔ PC1 port 0.
- Switch1 port 1 ↔ PC2 port 0.

**Follow-up Request:**

```text
You: Compare it with the reference network.
```

The agent selected:

```text
LLM selected: compare_topologies
```

The comparison returned:

```json
{
  "match": true,
  "source_node_count": 3,
  "copy_node_count": 3,
  "source_link_count": 2,
  "copy_link_count": 2,
  "differences": {
    "missing_nodes": [],
    "extra_nodes": [],
    "missing_links": [],
    "extra_links": []
  }
}
```

**Result: PASSED**

The agent correctly understood that "it" referred to Office-Test and that the reference network was Office-Reference.

It selected the correct comparison tool without requiring the user to repeat the project names.

The result confirmed that both projects had three nodes and two links, with no structural topology differences.

This demonstrated successful multi-turn context handling in Real Mode.

**Evidence:**

![Real GNS3 Session Memory](images/week-15/03-real-memory.jpg)

### Experiment 4 — SQLite Execution Logging

**Objective:** Verify that execution history remains available after the application closes.

**Procedure:**

1. Executed requests in Mock Mode.
2. Executed requests in Real Mode.
3. Closed the application.
4. Retrieved the execution history from SQLite.
5. Verified the recorded identifiers, execution modes, statuses, and tool counts.

**Recorded Executions:**

| Run ID | Mode | Status | Tool Calls |
|---|---|---|---|
| `e26b470b-cc6c-4aba-8c82-e7f9dd0334a6` | real | completed | 2 |
| `3a3e384a-c8d5-4bea-bb08-5ec76c7cc399` | mock | completed | 2 |

The execution records also contained UTC timestamps.

**Result: PASSED**

Execution history was successfully stored in SQLite.

Each request received a unique run identifier.

The history remained available after the application closed.

This confirmed that execution logging uses persistent storage rather than temporary conversation memory.

**Evidence:**

![Execution Logging](images/week-15/04-execution-logging.jpg)

### Experiment 5 — Task Tracking

**Objective:** Verify that the agent can track successful, failed, and cancelled executions.

**Procedure:**

1. Executed a normal agent request.
2. Checked the final task status.
3. Ran automated tests for successful, failed, and cancelled operations.
4. Verified the task state transitions.

**Expected Behavior:**

| Scenario | Expected Status |
|---|---|
| Normal execution | COMPLETED |
| Tool execution failure | FAILED |
| User declines repair | CANCELLED |
| User declines cloning | CANCELLED |
| Unexpected agent failure | FAILED |

**Result:**

The implementation recorded `COMPLETED` for successful Mock Mode requests, including the Test-Lab topology request and its follow-up (both shown in Experiment 1). Automated TaskTracker tests exercised completed, failed, and cancelled states; the complete Python test suite passed. A separate end-to-end CLI demonstration of `CANCELLED` being persisted to SQLite was not documented in this report.

The TaskTracker implementation distinguishes execution outcomes based on recorded tool results.

**Evidence:**

![Completed Task](images/week-15/05-task-completed.jpg)

![Task Status Tests](images/week-15/06-task-status-tests.jpg)

### Experiment 6 — Markdown Execution Report

**Objective:** Verify that a Markdown report can be generated from saved SQLite execution logs.

**Procedure:**

1. Selected a completed Real Mode execution.
2. Generated a Markdown report using its run ID.
3. Opened the generated report.
4. Checked the recorded execution information.

**Selected Run:**

```text
Run ID: 2ec5bd3c-8c67-46b1-a305-b5c5cf53225a
Mode: real
Status: COMPLETED
```

**Execution Results:**

| Metric | Value |
|---|---|
| Status | COMPLETED |
| Tool Calls | 3 |
| Total Duration | 4.46 seconds |
| First Tool | get_projects |
| Second Tool | get_topology |
| Third Tool | get_topology |

**Recorded Tool Durations:**

| Tool | Duration |
|---|---|
| get_projects | 30.50 ms |
| get_topology | 94.11 ms |
| get_topology | 82.20 ms |

The sum of recorded tool execution times was approximately 206.81 milliseconds.

The total execution duration was 4.46 seconds.

The remaining time included LLM processing and application overhead.

**Result: PASSED**

The Markdown report was generated successfully.

It included the execution identifier, timestamps, execution status, tool sequence, and timing information.

The report was based on recorded SQLite data.

**Evidence:**

![Markdown Execution Report](images/week-15/07-execution-report.jpg)

### Experiment 7 — Automated Testing

**Objective:** Verify that the new components work correctly and that previously implemented features remain functional.

**Procedure:**

Executed:

```bash
python -m pytest -v
```

The tests cover:

- Session Memory.
- Memory reset.
- SQLite execution logging.
- Run creation and completion.
- Tool execution recording.
- Task status transitions.
- Report generation.
- Previous GNS3 functions.
- Network recovery safety restrictions.

**Result:**

**66 passed** in the completed Week 15 Python test suite, as recorded before the later pre-Week-16 diagnostic changes. The test suite covered the earlier GNS3 functionality and the new memory, logging, tracking, and report-generation components.

**Evidence:**

![Automated Tests](images/week-15/08-pytest-results.jpg)

## Problems Encountered

### 1. Import Error

During Session Memory integration, several tests initially failed because the new module was imported using an incorrect path.

The agent module was located inside the `LLM` package.


### 2. Missing Execution History Method

During report generator testing, the test for retrieving recent executions failed.

The `ExecutionLogger` class did not contain the required `get_recent_runs()` method.


### 3. Execution Status Handling

The agent initially did not save a final failure status when the maximum number of execution steps was reached.

Also, an execution record could be created before request validation.


### 4. Session Memory and Permissions

Conversation memory improves usability but introduces an important security consideration.

Information from earlier messages must not automatically authorize new network modifications.


## Solutions

**Import error:** I updated module imports to use `from LLM.session_memory import SessionMemory`, matching the project's package structure.

**Missing execution history method:** I added `get_recent_runs()` to `ExecutionLogger` so saved SQLite runs could be retrieved and included in reports.

**Execution status handling:** I validated requests before starting run records and ensured that failures and maximum-step termination were recorded through `TaskTracker` and SQLite.

**Memory and authorization:** I kept conversation history separate from tool-level approval. Previous messages and earlier confirmations do not grant permission to modify GNS3 projects.

## What I Learned

During Week 15, I learned how to build supporting infrastructure for an LLM-powered agent.

I learned how to preserve conversation context across multiple user requests and how to store structured execution information in SQLite.

I also learned how to track task states and generate reports from saved execution logs.

An important lesson was that conversation memory, execution logging, and task tracking are different components.

Conversation memory helps the LLM understand the conversation.

Execution logging records what happened.

Task tracking describes the execution outcome.

Together, these components make the agent easier to test, debug, and evaluate.

## Limitations

The current implementation has several limitations:

- Session Memory is stored only during the active CLI session.
- Long conversations can increase the amount of context sent to the LLM.
- Execution logging stores selected metadata rather than complete tool arguments and responses.
- Task status is based on recorded execution events and does not always prove that the user's original goal was achieved.
- Tool execution duration can include waiting for manual approval.
- Generated reports do not independently verify network connectivity.
- Full evaluation of agent accuracy and efficiency has not yet been completed.

## Next Week

During Week 16, I plan to focus on evaluating the agent.

The planned work includes:

1. Creating a set of representative agent tasks.
2. Measuring task completion rates.
3. Evaluating tool selection and execution order.
4. Measuring execution time and tool call counts.
5. Testing failure and recovery scenarios.
6. Analyzing limitations and preparing results for the final defense.