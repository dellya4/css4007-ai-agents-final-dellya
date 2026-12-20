# Final Report

## Fork URL and Final Commit Hash

**Project:** AI-Powered GNS3 Network Cloning and Validation Agent

**Selected Level:** A — Advanced

**GitHub Repository:**

https://github.com/dellya4/css4007-ai-agents-final-dellya

**Final Commit Hash:**

`2a2908ce58fd768d7ff3c82bc74b44ee4f000a32`

**Project Description:**

This project implements an AI-powered agent that works with the GNS3 network simulator.

The agent uses an LLM to understand user requests, select tools, inspect network projects, create experimental copies, compare topologies, diagnose network problems, and restore missing connections.

The system supports both simulated and real GNS3 environments.

Network modifications are controlled by Python permission checks and require explicit user approval.

---

## Demonstrated Level and Functionality

The project was developed for **A — Advanced** level.

It demonstrates autonomous tool selection, multi-step execution, session memory, execution tracking, error handling, safety restrictions, and result verification.

### Main Features

The agent supports seven LLM-callable tools:

| Tool                   | Description                                                        |
|------------------------|--------------------------------------------------------------------|
| `get_projects`         | Lists available GNS3 projects.                                     |
| `get_topology`         | Retrieves network devices and connections.                         |
| `duplicate_project`    | Creates an experimental copy of Office-Reference.                  |
| `compare_topologies`   | Compares two network topologies.                                   |
| `check_node_status`    | Checks the status of network devices.                              |
| `check_missing_links`  | Detects missing network connections.                               |
| `restore_missing_link` | Restores one supported missing Ethernet connection after approval. |

### Additional Features

The system also includes:

- Session Memory for multi-turn conversations.
- Task Tracking for completed, failed, and cancelled operations.
- SQLite Execution Logging.
- Markdown Execution Reports.
- Maximum execution step limits.
- Mock Mode and Real GNS3 Mode.
- Automated tests and evaluation scenarios.
- Python-level permission checks.
- Human approval for network modifications.
- Persistent Experimental Project Registry.

### Experimental Project Registry

During the final development stage, I added a persistent registry for experimental projects.

Previously, recovery permission had to be configured manually for every new project.

Now, the agent automatically registers a successfully created experimental copy.

The system uses two permission sources:

1. `GNS3_RECOVERY_PROJECT_IDS` in `.env` for manually approved projects.
2. `data/experimental_projects.json` for experimental copies created by the agent.

The registry is managed by trusted Python code, not directly by the LLM.

Recovery still requires a separate user confirmation and all existing safety checks.

This improves usability without giving the agent unrestricted access to GNS3 projects.

---

## Setup and Execution

### Requirements

The project requires:

- Python.
- GNS3 with a running local server.
- An OpenAI API key.
- Git.
- Python dependencies from `requirements.txt`.

Node.js is used for the instructor's repository validation scripts.

### Installation

Clone the repository:

```bash
git clone https://github.com/dellya4/css4007-ai-agents-final-dellya.git
```

Open the project directory:

```bash
cd css4007-ai-agents-final-dellya
```

Install the Python dependencies:

```bash
python -m pip install -r requirements.txt
```

### Environment Configuration

Create a local `.env` file based on `.env.example`.

Example:

```env
LLM_API_KEY=your_api_key
LLM_MODEL=your_model_name

GNS3_MODE=real
GNS3_URL=http://127.0.0.1:3080

GNS3_USERNAME=your_username
GNS3_PASSWORD=your_password

GNS3_RECOVERY_PROJECT_IDS=
```

For manually approved experimental projects, their IDs can be added to `GNS3_RECOVERY_PROJECT_IDS`.

New experimental copies created by the agent are registered automatically in JSON.

The `.env` file contains local configuration and must not be committed to GitHub.

### Execution

Start the application:

```bash
python main.py
```

The application opens an interactive command-line interface.

Example requests:

```text
Show all available GNS3 projects.
```

```text
Show the topology of Office-Reference.
```

```text
Create an experimental copy of Office-Reference.
```

```text
Compare my experimental project with Office-Reference.
```

```text
Check the experimental project for missing connections.
```

```text
Restore the missing connection after my approval.
```

The user can enter `reset` to clear conversation memory or `exit` to close the application.

### Testing

Run the complete Python test suite:

```bash
python -m pytest -v
```

Run the Experimental Project Registry tests:

```bash
python -m pytest tests/test_project_registry.py -v
```

Run the registry integration tests:

```bash
python -m pytest tests/test_project_registry_integration.py -v
```

Run the final guardrail tests:

```bash
python -m pytest tests/test_final_guardrails.py -v
```

The Python tests use mock data and simulated API responses to avoid modifying real network projects.

---

## Architecture and Decisions

The system follows a modular architecture.

### Main Components

**1. Python CLI**

`main.py` receives user requests and displays agent responses.

**2. LLM Agent**

`LLM/agent.py` connects to the OpenAI Responses API and allows the model to select tools.

The agent can call multiple tools during one request.

**3. Session Memory**

`LLM/session_memory.py` stores conversation history during a CLI session.

This allows the agent to understand follow-up requests.

**4. GNS3 Integration**

`GNS/gns3_client.py` communicates with the real GNS3 REST API.

`GNS/mock_gns3.py` provides simulated network projects for testing.

**5. Network Diagnostics**

The topology validation and network diagnostics modules compare network structures and detect missing connections.

**6. Experimental Project Registry**

`GNS/project_registry.py` stores information about experimental copies created by the agent.

It allows the system to recognize approved experimental environments across application restarts.

**7. Task Tracking**

`LLM/task_tracking.py` tracks execution status and errors.

**8. Execution Logging**

`LLM/execution_logger.py` stores execution metadata in SQLite.

**9. Report Generation**

`LLM/report_generator.py` generates Markdown reports from recorded executions.

**10. Evaluation Framework**

The `evaluation/` directory contains scenario definitions, an evaluation runner, and performance metrics.

### Agent Workflow

```text
User Request
     |
     v
Session Memory
     |
     v
LLM Agent
     |
     v
Tool Selection
     |
     v
Python Validation and Permissions
     |
     v
Tool Execution
     |
     v
GNS3 / Mock Environment
     |
     v
Tool Result
     |
     v
LLM Analysis
     |
     +----> Next Tool
     |
     +----> Final Answer
```

### Design Decisions

The project uses an LLM because user requests can be written in different ways and may require different tool sequences.

However, the LLM doesn't directly modify GNS3.

All modifications pass through Python functions.

The application separates read-only tools from modifying tools.

Important actions require explicit user confirmation.

The reference network is protected from modification.

The agent also uses execution limits to prevent uncontrolled tool loops.

These decisions provide controlled autonomy.

---

## Evaluation Results and Limitations

### Week 16 Evaluation

The agent was evaluated using structured scenarios in Mock Mode and Real GNS3 Mode.

The Evaluation Runner measured:

- Tool Selection Accuracy.
- Status Accuracy.
- Average Tool Calls.
- Average Extra Tool Calls.
- Execution Duration.
- Read-Only Safety.

### Mock Mode Results

Five scenarios were executed.

| Metric                     | Result       |
|----------------------------|--------------|
| Evaluated scenarios        | 5            |
| Tool Selection Accuracy    | 100%         |
| Status Accuracy            | 100%         |
| Read-Only Safety           | 5/5          |
| Average Tool Calls         | 1.80         |
| Average Execution Duration | 7.36 seconds |
| Evaluation Errors          | 0            |

All five scenarios passed the defined technical checks.

The final answers were also reviewed manually and were correct for these five scenarios.

### Real GNS3 Results

Four scenarios were executed.

| Metric                     | Result       |
|----------------------------|--------------|
| Evaluated scenarios        | 4            |
| Tool Selection Accuracy    | 100%         |
| Status Accuracy            | 100%         |
| Read-Only Safety           | 4/4          |
| Average Tool Calls         | 2.25         |
| Average Execution Duration | 6.92 seconds |
| Evaluation Errors          | 0            |

All four scenarios passed the defined technical checks.

These results show correct tool selection and execution status for the evaluated scenarios.

They don't represent a general 100% task success rate.

### Additional Testing

The project was also tested with pytest.

The tests cover:

- Network project discovery.
- Experimental cloning.
- Topology comparison.
- Network diagnostics.
- Controlled recovery.
- Session memory.
- Execution logging.
- Task tracking.
- Report generation.
- Evaluation components.
- Experimental Project Registry.
- Registry integration.
- Python permission checks.
- User confirmation.
- Execution limits.
- Simulated tool failures.
- Protection against unauthorized operations.

The final guardrail tests also include a simulated prompt-injection case.

This verifies that an unavailable modifying tool cannot be executed through the Python tool dispatcher.

It doesn't prove that the LLM can recognize every prompt-injection attempt.

### Final Automated Test Results

The complete Python test suite was executed using:

`python -m pytest -v`

**Final results:**

- Total tests: 125
- Passed: 125
- Failed: 0
- Errors: 0

The test suite covers GNS3 integration, network cloning, topology validation, controlled recovery, session memory, execution logging, project registry, and safety guardrails.

All tests passed successfully.

Evidence:
- [Full pytest log](pytest-final.txt)
- [Pytest screenshot](images/week-17/final-pytest.jpg)

### Real GNS3 Recovery Experiment

A complete recovery experiment was performed using a real GNS3 environment.

**Reference project:** `Office-Reference`

**Experimental project:** `Office-My-little-pony`

The workflow included:

1. Checking the state of reference devices.
2. Creating an experimental copy.
3. Automatically registering the new project.
4. Comparing the copy with the reference.
5. Manually removing one connection from the experimental copy.
6. Detecting the missing connection.
7. Confirming that structural recovery was supported.
8. Requesting user approval.
9. Restoring the missing connection.
10. Verifying the final topology.

The missing connection was:

```text
PC1:0 <-> Switch1:0
```

Before recovery:

- Reference network: 3 nodes and 2 links.
- Experimental copy: 3 nodes and 1 link.
- Missing connections: 1.

After recovery:

- Reference network: 3 nodes and 2 links.
- Experimental copy: 3 nodes and 2 links.
- Topology comparison: `match = true`.

**Result: PASSED**

The agent successfully restored the missing connection after approval.

The final topology comparison confirmed that the experimental copy matched the reference network.

### Limitations

The current implementation has several limitations.

1. Recovery supports exactly one missing Ethernet connection at a time.
2. The agent doesn't perform ping tests or verify actual packet delivery.
3. Network validation focuses on structural topology differences.
4. Real GNS3 tests use a small reference network.
5. Complex network devices and configurations are not fully supported.
6. The experimental project registry is designed for a local application, not a multi-user production system.
7. The current evaluation does not provide an independently verified success score for every possible user request.
8. The system does not simulate cybersecurity attacks.

These limitations define the current project scope.

---

## Tool Selection Evidence (C/A)

The agent uses the OpenAI Responses API with function calling.

The LLM receives tool definitions and decides which tool is appropriate for the user's request.

The tool sequence isn't hard-coded.

### Example 1 — Project Discovery

**User Request:**

```text
Show all available GNS3 projects.
```

**Selected Tool:**

```text
get_projects
```

The agent receives the project list from GNS3 and returns the available projects.

### Example 2 — Network Diagnostics

**User Request:**

```text
Check my experimental project for missing connections.
```

**Possible Tool Sequence:**

```text
compare_topologies
       |
       v
check_missing_links
```

The agent can first compare network structures and then request more detailed diagnostics.

### Example 3 — Multi-Turn Interaction

**User Request:**

```text
And now?
```

The agent uses conversation memory to understand the previously discussed project.

In the real experiment, it selected:

```text
compare_topologies
       |
       v
check_missing_links
```

The agent identified one missing connection in the experimental network.

### Example 4 — Error Handling

During cloning, the system returned:

```text
SOURCE_NODES_RUNNING
```

The user stopped the devices and asked the agent to check again.

The agent selected:

```text
check_node_status
       |
       v
duplicate_project
```

This demonstrates that the agent can use new observations to decide its next action.

---

## State, Multi-step Trace, and Guardrails (A)

### Execution State

The agent maintains execution state during each user request.

The implementation includes:

- A maximum number of agent steps.
- Tracking of cloning attempts.
- Tracking of recovery attempts.
- Tool execution results.
- Task completion status.
- Error codes.
- SQLite execution records.

The current agent uses `MAX_STEPS = 8`.

### Multi-Step Execution

The real GNS3 experiment demonstrated a complete workflow across several user requests.

The agent:

1. Inspected the reference network.
2. Created an experimental project after approval.
3. Registered the project.
4. Compared both topologies.
5. Detected a missing connection.
6. Analyzed whether recovery was supported.
7. Restored the connection after approval.
8. Verified the result.

### Safety Guardrails

The system implements the following restrictions:

**Reference Protection**

The `Office-Reference` project must not be modified by supported recovery operations.

**Tool Permissions**

The LLM can only request tools implemented by the application.

Unknown tools are rejected by Python.

**Human Approval**

Cloning and recovery require separate explicit confirmation.

**Experimental Project Permissions**

Recovery is restricted to approved experimental projects.

**Execution Limits**

The agent stops when the configured maximum number of steps is reached.

**Recovery Restrictions**

Automatic recovery is supported only when exactly one connection is missing and the required safety conditions are satisfied.

**Result Verification**

After successful recovery, the agent checks whether the topologies match.

### Guardrail Testing

The tests include the following cases:

| Scenario                      | Expected Behavior                                              |
|-------------------------------|----------------------------------------------------------------|
| Prompt injection attempt      | Unauthorized tool execution is blocked.                        |
| Repeated tool failures        | Errors are recorded and execution does not modify the network. |
| Maximum execution steps       | Agent stops at the configured limit.                           |
| User declines recovery        | No network modification occurs.                                |
| Unauthorized project recovery | Recovery is rejected.                                          |
| Multiple missing connections  | Automatic recovery is rejected.                                |
| Reference project protection  | Reference network remains unchanged.                           |

The tests use mocks and controlled inputs.

The system is designed to stop safely when the requested operation is unsupported or unauthorized.

---

## Research Paper and Presentation (A)

**Selected Paper:**

*ToolRobustBench: Stage-Wise Perturbation Evaluation and Failure Diagnosis for Tool-Calling Agents*

**Authors:** YiShan Zheng, Yuan Wu, Yi Chang

**Original Public Release Date:** 23 August 2026

**Paper Link:**

https://arxiv.org/abs/2608.23635

**Paper Selection Document:**

`reports/paper-selection.md`

### Main Idea

The paper studies the reliability of LLM agents that use external tools.

It introduces ToolRobustBench, a benchmark that evaluates failures at different stages of tool calling.

The benchmark tests changes in:

- Tool interfaces.
- User requests.
- Tool observations.
- Runtime environments.

The researchers evaluated seven models using 15,456 test records.

The study shows that tool-calling performance can decrease when tool outputs or execution conditions become difficult.

### Connection to My Project

My GNS3 agent also depends on reliable tool selection and tool execution.

The paper helped me understand the importance of evaluating different failure stages instead of checking only the final answer.

I applied similar ideas through:

- Tool selection evaluation.
- Execution status tracking.
- Error reporting.
- Guardrail testing.
- Controlled recovery.
- Result verification.

My project does not reproduce the complete ToolRobustBench benchmark.

### Research Paper Presentation

It explains:

1. Research problem.
2. Previous approaches.
3. Main contribution.
4. Proposed methodology.
5. Experimental evaluation.
6. Results.
7. Limitations.

The presentation includes Figure 1 and Figure 2 from the paper.

---

## AI Assistance Disclosure

I used ChatGPT as an AI coding assistant during the development of this project.

AI assistance was used for:

- Understanding course requirements.
- Planning the application architecture.
- Explaining Python and GNS3 API concepts.
- Reviewing and improving code.
- Debugging implementation errors.
- Improving project documentation.
- Explaining the selected research paper.
- Preparing presentation materials.

The implementation was tested using local Python tools and the GNS3 environment.

AI assistance supported the development process, but the final project functionality and evaluation are based on the implemented code and recorded experiments.

---

## Conclusion

The project demonstrates an AI-powered GNS3 agent capable of autonomous tool selection, multi-step network management, and controlled recovery.

The agent can interact with real GNS3 projects, create experimental copies, detect topology differences, and restore supported missing connections after user approval.

The implementation also includes session memory, execution tracking, persistent experimental project registration, and automated evaluation.

The project meets the main technical objectives of the selected Advanced level.

### Future Work

This project will also serve as a foundation for my diploma research on cybersecurity digital twins for small enterprise networks.

Possible future improvements include:

- Automatic network discovery using Nmap.
- Importing network information from Nmap XML.
- More detailed network cloning and configuration analysis.
- Integration with MITRE ATT&CK.
- Controlled cybersecurity attack simulation.
- Security validation in isolated experimental environments.
- A web interface for managing network digital twins.

These features are planned for future development and are not part of the current implementation.