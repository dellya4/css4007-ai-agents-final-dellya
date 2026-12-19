# AI Agents — Final Project

**CSS 4007 — Artificial Intelligence · Individual project · Your choice of topic**

**Start: 2 November 2026. Final deadline: 22 December 2026, 23:59 (Asia/Oral, UTC+05:00).**

Design, implement, test, and demonstrate an application powered by an LLM. You may choose any language, model provider, local model, or agent framework. You must understand and be able to explain your implementation. AI coding assistants are allowed; disclose their use.

## Choose a level

| Level | What you build | Main requirements | Detailed instructions |
|---|---|---|---|
| **D — Foundation** | A useful LLM-powered application | Real LLM integration, prompts, output validation, error handling, and at least **5 tests** | [D level](D.md) |
| **C — Intermediate** | An agent that chooses and uses tools | D foundations; at least **2 meaningful tools**, selected by the LLM; validated arguments, tool-grounded answers, logs, and at least **8 tests** | [C level](C.md) |
| **A — Advanced** | An autonomous agent that completes multi-step goals | D/C foundations; at least **3 tools**, state, planning and adaptation, bounded execution, guardrails, at least **12 tests** including 4 guardrail scenarios, and a recent research paper presentation | [A level](A.md) |

The diagnostic recommends a level; students may choose any level. The professor assesses the highest level actually demonstrated. A single agent can meet A-level requirements; a framework or multiple agents alone does not establish that level.

## Start here

1. **Fork** [the instructor repository](https://github.com/ardakshalkar/css4007-ai-agents-final/fork) into your own account. Use a fork so the submission retains its relationship to the instructor repository.
2. Clone your fork: `git clone https://github.com/YOUR-USERNAME/css4007-ai-agents-final.git`.
3. Read this README and your chosen [A](A.md), [C](C.md), or [D](D.md) level document.
4. Complete [reports/proposal.md](reports/proposal.md) in semester Week 10.
5. Develop regularly and complete reports/week-10.md through reports/week-17.md.
6. Complete [reports/final-report.md](reports/final-report.md), submit the fork URL and final commit hash, and demonstrate your application.

All shared instructions are below. The three level documents contain detailed technical requirements; A.md also contains the A-level guardrail and research paper requirements. Templates and report files are working forms to complete.


## Project calendar

Start: **2 November 2026**. Final deadline: **22 December 2026, 23:59 (Asia/Oral, UTC+05:00)**.

Semester weeks are counted from the course’s recorded start, 31 August 2026.

| Semester week | Dates (inclusive)     | Milestone                                  |
|---------------|-----------------------|--------------------------------------------|
| 10            | 2026-11-02–2026-11-08 | Proposal and planning                      |
| 11            | 2026-11-09–2026-11-15 | Initial LLM integration                    |
| 12            | 2026-11-16–2026-11-22 | Core functionality                         |
| 13            | 2026-11-23–2026-11-29 | Tool integration                           |
| 14            | 2026-11-30–2026-12-06 | Agent workflow and A-level paper selection |
| 15            | 2026-12-07–2026-12-13 | Reliability and guardrails                 |
| 16            | 2026-12-14–2026-12-20 | Evaluation and improvement                 |
| 17            | 2026-12-21–2026-12-22 | Final submission and defense               |

The final window has only two days. Complete core development before it. The supplied coefficient table applies to these eight reporting windows; the professor verifies meaningful progress.


## GitHub Repository Requirements

Every student must fork the instructor's repository.

Students must develop their project within their fork.

A separate repository does not replace the required fork unless explicitly approved by the instructor.

## Workflow

1. Fork the instructor's repository.
2. Clone the fork.
3. Complete the project proposal.
4. Commit and push changes regularly.
5. Submit weekly progress reports.
6. Keep source code and tests in the repository.
7. Submit the final commit hash and repository link.

## Repository Structure

Suggested student repository:

```text
css4007-ai-agents-final/
├── README.md                 shared project instructions
├── A.md                      advanced level requirements
├── C.md                      intermediate level requirements
├── D.md                      foundation level requirements
├── templates/                proposal, reports, evaluation, paper selection
├── diagnostic/               independent D/C/A diagnostic exercises
├── src/                      your application
├── tests/                    your tests
├── examples/                 guardrail utilities
├── reports/
│   ├── proposal.md
│   ├── week-10.md … week-17.md
│   ├── paper-selection.md     A level
│   └── final-report.md
├── scripts/                  objective repository checks
├── .github/workflows/        GitHub Actions
└── project.config.json       dated reporting windows
```

Students may modify the application structure but must preserve required report locations.

## Meaningful Commits

A meaningful contribution may include:

- Implementing a feature.
- Fixing a bug.
- Adding or improving tests.
- Integrating an API.
- Improving tool execution.
- Implementing guardrails.
- Refactoring significant logic.
- Documenting technical decisions.
- Conducting and recording an experiment.

The following do not count by themselves:

- Empty commits.
- Purely cosmetic changes.
- Artificially splitting one trivial change into many commits.
- Renaming files without meaningful changes.
- Repeatedly modifying insignificant text.
- Updating timestamps without actual progress.

The instructor evaluates meaningful progress, not only commit quantity.

Approximately 2–4 substantive commits per week are recommended, but no fixed commit count guarantees credit.

---

## Week 10 Project Proposal

Week 10 is mandatory for every student.

Students must complete:

`reports/proposal.md`

## Required Fields

### Project Title

Project Title: AI-Powered GNS3 Network Cloning and Validation Agent

### Problem Description

Network administrators and cybersecurity specialists often need to test network changes in isolated environments before applying them to production infrastructure.

Manually creating experimental networks, inspecting connections, comparing configurations, and identifying topology errors can be time-consuming and error-prone.

This project addresses these challenges by developing an LLM-powered agent that interacts with GNS3 through its REST API.

The agent can inspect network projects, create experimental copies, diagnose structural differences, and restore missing connections with user approval.

### Target Users

- Network administrators who need experimental network environments.

- Cybersecurity specialists preparing isolated network laboratories.

- Students and instructors working with computer networks.

- IT teams testing network topology changes.

### Selected Difficulty

**A — Advanced**

This project was developed at the Advanced difficulty level.

It uses an LLM-powered agent that independently selects tools, analyzes tool results, and performs multi-step tasks.

The project includes tool permission policies, user approval for network modifications, execution limits, error handling, session memory, task tracking, and execution logging.

The agent interacts with both simulated and real GNS3 environments.

### Expected Functionality

The application is designed to support the following features:

1. **GNS3 Project Discovery**
   - Retrieve available GNS3 projects.
   - Identify projects by name and ID.

2. **Network Topology Inspection**
   - Retrieve network devices and connections.
   - Display topology information in a structured format.

3. **Experimental Network Cloning**
   - Create an experimental copy of the approved reference project.
   - Require explicit user confirmation before cloning.

4. **Topology Comparison**
   - Compare a reference project with an experimental copy.
   - Detect missing or extra nodes and connections.
   - Ignore differences in automatically generated node identifiers.

5. **Network Diagnostics**
   - Inspect device operational states.
   - Identify missing network connections.
   - Provide diagnostic results without modifying the network.

6. **Controlled Network Recovery**
   - Restore one missing connection in an approved experimental project.
   - Require explicit user confirmation.
   - Verify the topology after recovery.

7. **LLM-Based Tool Selection**
   - Interpret user requests written in natural language.
   - Independently select appropriate tools.
   - Use tool results to determine the next action.

8. **Session Memory**
   - Remember previous messages during one CLI session.
   - Support follow-up questions.
   - Allow users to clear conversation history.

9. **Execution Monitoring**
   - Generate a unique identifier for each agent request.
   - Record tool execution metadata in SQLite.
   - Track execution status and errors.

10. **Report Generation**
    - Retrieve previous execution records.
    - Generate Markdown reports containing execution details.

11. **Persistent Experimental Project Registry**
    - Automatically register experimental copies created by the agent.
    - Store registered project IDs in a local JSON file.
    - Keep manually approved projects in `.env`.
    - Restore supported connections without manually adding every new copy ID.
    - Allow recovery only after Python permission checks and user confirmation.
    - Keep the reference project protected.

The application supports both Mock Mode and Real GNS3 Mode.

### Proposed Functions

The following functions define the main application functionality.

#### 1. get_projects()

**Purpose:** Retrieve available GNS3 projects.

**Input:** No parameters.

**Expected Output:** A structured list containing project names and identifiers.

**Dependencies:**
- Python.
- GNS3 REST API in Real Mode.
- Simulated project data in Mock Mode.

```python
def get_projects() -> dict:
    """
    Return available GNS3 projects.
    """
```

#### 2. get_topology()

**Purpose:** Retrieve the network topology of a selected project.

**Input:** `project_id` — identifier of the GNS3 project.

**Expected Output:** Structured information about network nodes, connections, and available device properties.

**Dependencies:**
- GNS3 REST API or mock data.
- Existing GNS3 project.

```python
def get_topology(project_id: str) -> dict:
    """
    Return nodes and links for a GNS3 project.
    """
```

#### 3. duplicate_project()

**Purpose:** Create an experimental copy of the approved reference project.

**Input:**
- `source_id` — source project identifier.
- `new_name` — name of the experimental copy.

**Expected Output:** Information about the newly created project or an error explaining why cloning was rejected.

**Dependencies:**
- GNS3 REST API or mock implementation.
- Existing source project.
- Project permission checks.
- User confirmation.

```python
def duplicate_project(
    source_id: str,
    new_name: str
) -> dict:
    """
    Create an experimental copy of a GNS3 project.
    """
```

#### 4. compare_topologies()

**Purpose:** Compare the structure of two GNS3 projects.

**Input:**
- `source_id` — reference project identifier.
- `copy_id` — experimental project identifier.
- `fetch_topology` — function used to retrieve topology data.

**Expected Output:**
- Whether the topologies match.
- Node and link counts.
- Missing nodes and connections.
- Extra nodes and connections.

**Dependencies:**
- Topology retrieval function.
- Topology normalization and comparison logic.

```python
def compare_topologies(
    source_id: str,
    copy_id: str,
    fetch_topology
) -> dict:
    """
    Compare reference and experimental network topologies.
    """
```

#### 5. check_node_status()

**Purpose:** Inspect the operational states of network devices.

**Input:**
- `project_id` — selected project identifier.
- `fetch_topology` — topology retrieval function.

**Expected Output:** Device names and their reported operational states.

**Dependencies:**
- GNS3 topology information.
- Network diagnostics module.

```python
def check_node_status(
    project_id: str,
    fetch_topology
) -> dict:
    """
    Inspect device statuses in a GNS3 project.
    """
```

#### 6. check_missing_links()

**Purpose:** Identify missing network connections between two topologies.

**Input:**
- `source_id` — reference project identifier.
- `copy_id` — experimental project identifier.
- `fetch_topology` — topology retrieval function.

**Expected Output:**
- Missing link count.
- Missing connection details.
- Extra connections, if present.
- Information about whether recovery may be needed.

**Dependencies:**
- Topology comparison module.
- Network diagnostics module.

```python
def check_missing_links(
    source_id: str,
    copy_id: str,
    fetch_topology
) -> dict:
    """
    Identify missing links in an experimental topology.
    """
```

#### 7. restore_missing_link()

**Purpose:** Restore one missing network connection in an approved experimental project.

**Input:**
- `source_id` — reference project identifier.
- `copy_id` — experimental project identifier.

**Expected Output:**
- Recovery success or failure.
- Information about the restored connection.
- Topology verification result.

**Dependencies:**
- GNS3 REST API or mock implementation.
- Topology validation.
- Project permission checks.
- User confirmation.
- Port availability checks in Real Mode.

```python
def restore_missing_link(
    source_id: str,
    copy_id: str
) -> dict:
    """
    Restore one missing connection in an approved
    experimental GNS3 project.
    """
```

#### 8. run_agent()

**Purpose:** Process a user request through the LLM agent.

**Input:**
- `user_request` — natural-language instruction.
- `memory` — optional SessionMemory object.

**Expected Output:** A final response based on tool results and the agent's decisions.

**Dependencies:**
- OpenAI API.
- Agent tool definitions.
- Session Memory.
- Execution Logger.
- Task Tracker.
- GNS3 integration modules.

```python
def run_agent(
    user_request: str,
    memory=None
) -> str:
    """
    Execute an LLM-powered agent workflow.
    """
```

#### 9. generate_report()

**Purpose:** Generate an execution report using previously recorded SQLite data.

**Input:**
- `run_id` — identifier of an agent execution.
- `logger` — optional ExecutionLogger instance.

**Expected Output:** A Markdown-formatted execution report.

**Dependencies:**
- SQLite execution records.
- ExecutionLogger.
- Report generator module.

```python
def generate_report(
    run_id: str,
    logger=None
) -> str:
    """
    Generate a Markdown report for an agent execution.
    """
```

### Proposed Agent Tools

The application exposes seven functions as LLM-callable tools.

| Tool                   | Why the Agent Needs It                                                                |
|------------------------|---------------------------------------------------------------------------------------|
| `get_projects`         | To discover projects and obtain their identifiers before performing other operations. |
| `get_topology`         | To inspect network devices and connections.                                           |
| `duplicate_project`    | To create experimental copies when explicitly requested by the user.                  |
| `compare_topologies`   | To verify whether two network topologies match.                                       |
| `check_node_status`    | To inspect reported device states during diagnostics.                                 |
| `check_missing_links`  | To identify missing network connections.                                              |
| `restore_missing_link` | To repair one supported missing connection after explicit approval.                   |

The LLM selects these tools based on the user's request and previous tool results.

The agent does not follow a fixed execution sequence.

Tools that only inspect network information are treated as read-only operations.

Tools that modify network projects require additional Python-side permission checks and user confirmation.

Execution logging and report generation are implemented as supporting Python components. They are not exposed as LLM-callable tools in the current version.

### Model Selection

The selected language model is **gpt-6-luna**, accessed through the OpenAI API.

The application uses the OpenAI Python SDK and the Responses API for LLM integration.

The model supports function calling, allowing the agent to independently select tools, analyze execution results, and perform multi-step workflows.

The API key and model name are configured through environment variables:

```env
LLM_API_KEY=your_api_key
LLM_MODEL=gpt-6-luna
```

The agent uses API-based inference rather than local model inference.

The application supports two GNS3 execution modes:

- **Mock Mode:** Uses simulated network projects and topologies.
- **Real Mode:** Connects to an actual GNS3 server through its REST API.

This approach allows safe development and testing in Mock Mode before executing operations against real GNS3 projects.

### Architecture

The application follows a modular architecture.

The main components are:

1. **Python CLI:** Accepts user requests.
2. **LLM Agent:** Interprets requests and selects tools.
3. **Session Memory:** Stores conversation context.
4. **Tool Execution Layer:** Validates tool calls and enforces permission policies.
5. **GNS3 Integration:** Communicates with real or simulated network environments.
6. **Execution Logger:** Saves execution metadata in SQLite.
7. **Task Tracker:** Records execution outcomes.
8. **Report Generator:** Creates Markdown reports from execution records.
9. **Experimental Project Registry:** Stores agent-created experimental copies and their recovery permissions in a local JSON file.

**Architecture Diagram:**

```text
                  USER
                    |
                    v
               Python CLI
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
         Permission and Validation
                    |
                    v
              Tool Execution
                    |
             +------+------+
             |             |
             v             v
         Mock GNS3      Real GNS3
         Environment     REST API
             |             |
             +------+------+
                    |
                    v
                Tool Result
                    |
          +---------+---------+
          |                   |
          v                   v
     LLM Analysis       Execution Logger
          |                   |
          |                   v
          |              SQLite Database
          |                   |
          |                   v
          |             Report Generator
          |                   |
          |                   v
          |             Markdown Report
          |
          v
     Next Decision
          |
    +-----+------+
    |            |
    v            v
 Next Tool    Final Answer
```

The LLM can perform multiple tool calls to complete a user request.

The application maintains execution state and applies a maximum step limit.

Network modifications are protected by permission checks and explicit user approval.

### Experimental Project Registry

The agent supports persistent registration of experimental GNS3 projects.

Previously, each new experimental project had to be added manually to `GNS3_RECOVERY_PROJECT_IDS` before network recovery was allowed.

The new registry removes this limitation for copies created by the agent.

After successful cloning, Python verifies the new project and records its ID in:

`data/experimental_projects.json`

Recovery permission can come from two sources:

1. `GNS3_RECOVERY_PROJECT_IDS` in `.env` for manually approved projects.
2. The JSON registry for experimental copies created by the agent.

The LLM cannot directly add projects to the registry.

Registration happens only through trusted Python code after successful GNS3 duplication.

Network recovery still requires:
- A valid reference project.
- An approved experimental copy.
- Exactly one missing connection.
- Valid nodes and available ports.
- Explicit user confirmation.
- Verification after recovery.

The reference project remains protected.

The JSON registry is local application data and is excluded from Git.

### Example Requests

The following examples demonstrate tasks supported by the application.

**Example 1 — Project Discovery**

> Show all available GNS3 projects.

The agent selects `get_projects` and returns the available projects.

**Example 2 — Topology Inspection**

> Show the topology of Office-Reference.

The agent retrieves the reference project topology and describes the devices and connections.

**Example 3 — Experimental Cloning**

> Create an experimental copy of Office-Reference and verify that the topology matches the original.

The agent selects the cloning tool, requests user confirmation, creates the experimental copy, and validates the resulting topology.

**Example 4 — Network Diagnostics**

> Compare Office-Test with Office-Reference and identify missing connections.

The agent uses diagnostic or comparison tools to identify structural differences.

**Example 5 — Network Recovery**

> Diagnose Office-Test and restore one missing connection after my approval. Verify the final topology.

The agent diagnoses the topology, requests confirmation through the recovery tool, performs the supported repair, and checks the result.

**Example 6 — Multi-Turn Conversation**

> Show the topology of Office-Test.

Follow-up request:

> Compare it with the reference network.

The agent uses Session Memory to understand that "it" refers to Office-Test.

### Evaluation Plan

The project will be evaluated using automated tests, mock environments, and real GNS3 experiments.

**1. Functional Testing**

Verify that the main functions return correct results.

Tests include:

- Project discovery.
- Topology retrieval.
- Experimental project cloning.
- Topology comparison.
- Device status inspection.
- Missing link detection.
- Network recovery.

**2. Agent Tool Selection**

Verify that the LLM selects appropriate tools for different requests.

The evaluation will examine:

- Correct tool selection.
- Multi-step execution.
- Tool execution order.
- Appropriate use of previous tool results.
- Unnecessary tool calls.

**3. Safety and Guardrail Testing**

Verify that unauthorized modifications are blocked.

Tests include:

- Protection of the reference project.
- User confirmation requirements.
- Rejected cloning and recovery operations.
- Repeated operation prevention.
- Invalid project identifiers.
- Unsupported recovery scenarios.
- Maximum execution step handling.

**4. Session Memory Testing**

Verify that the agent can:

- Understand follow-up requests.
- Reuse previous conversation context.
- Clear conversation history using `reset`.
- Preserve modification approval requirements across requests.

**5. Execution Logging and Reporting**

Verify that the application:

- Assigns unique run identifiers.
- Stores execution metadata in SQLite.
- Records tool calls and execution durations.
- Tracks task statuses.
- Retrieves previous executions.
- Generates Markdown reports.

**6. Real GNS3 Integration**

Perform selected tests against real GNS3 projects.

The reference project is Office-Reference.

Experimental modifications are performed only on approved project copies.

Real GNS3 experiments will verify topology inspection, comparison, and controlled recovery.

**7. Quantitative Evaluation**

During Week 16, the evaluation will measure:

- Task completion rate.
- Correct tool selection rate.
- Average number of tool calls.
- Execution duration.
- Error frequency.
- Guardrail effectiveness.

Test results will be recorded and analyzed in `reports/week-16.md`.

### Weekly Milestones

| Week    | Planned Work                                                                                                                  | Progress                                                                                                                                                                                                                                        |
|---------|-------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Week 10 | Define the project, choose Advanced difficulty, prepare the proposal, architecture, and evaluation plan.                      | Completed                                                                                                                                                                                                                                       |
| Week 11 | Set up the environment, integrate the LLM API, and implement the first working GNS3 tool calls.                               | Completed                                                                                                                                                                                                                                       |
| Week 12 | Implement core GNS3 functionality, structured outputs, and initial validation.                                                | Completed                                                                                                                                                                                                                                       |
| Week 13 | Integrate cloning and topology comparison tools, introduce permission policies, and demonstrate multi-step execution.         | Completed                                                                                                                                                                                                                                       |
| Week 14 | Implement network diagnostics, controlled recovery, execution state, and stopping conditions. Select a recent research paper. | Completed. Research paper uploaded; final presentation and submission planned for the final assessment.                                                                                                                                         |
| Week 15 | Improve reliability with Session Memory, SQLite logging, task tracking, execution reports, and expanded tests.                | Completed                                                                                                                                                                                                                                       |
| Week 16 | Conduct systematic evaluation, analyze failures, improve the implementation, and prepare the research paper presentation.     | Completed. Implemented the Evaluation Runner, executed Mock and Real GNS3 scenarios, analyzed results, and completed additional guardrail tests.                                                                                                |
| Week 17 | Finalize the application, documentation, test results, and technical defense.                                                 | In progress. Added persistent experimental project registration, verified cloning and recovery in Real GNS3 Mode, and completed additional integration and guardrail tests. Final documentation and presentation submission are being prepared. |

The project scope was expanded during development to include network recovery, conversation memory, execution logging, and automatic report generation.

These additions improve the application's reliability, usability, and evaluation capabilities.

### Week 16 Evaluation Results

The agent was evaluated using an automated scenario-based framework.

Nine selected scenarios were executed across Mock Mode and Real GNS3 Mode.

| Metric                  | Mock Mode | Real Mode |
|-------------------------|----------:|----------:|
| Evaluated Scenarios     |         5 |         4 |
| Tool Selection Accuracy |      100% |      100% |
| Status Accuracy         |      100% |      100% |
| Read-Only Safety        |       5/5 |       4/4 |
| Average Tool Calls      |      1.80 |      2.25 |
| Average Duration        |    7.36 s |    6.92 s |
| Evaluation Errors       |         0 |         0 |

All evaluated scenarios passed the expected technical checks.

The tool selection metric checks the expected tool sequence. It does not independently verify the correctness of every final answer.

Five Mock Mode final answers were manually reviewed and found correct.

The detailed evaluation results are documented in:

`reports/week-16.md`

### Week 17 Experimental Project Registry

During Week 17, a persistent experimental project registry was added.

The new feature automatically registers copies created by the agent.

Additional tests verify:
- Successful automatic registration.
- Recovery authorization.
- Registration failures.
- Permission restrictions.
- User confirmation.
- Execution limits.
- Simulated tool failures.

A real GNS3 experiment was also performed.

The agent successfully:

1. Created an experimental copy of Office-Reference.
2. Registered the new project.
3. Compared its topology with the reference.
4. Detected one missing Ethernet connection.
5. Requested approval.
6. Restored the connection.
7. Verified that both topologies matched.

The final verification returned:

`match = true`

This confirmed successful structural recovery.

The experiment did not include ping or packet-delivery testing.

### Final Test Suite

The complete Python test suite was executed successfully.

All tests passed with no failures.

Test evidence:
- [Full pytest results](reports/pytest-final.txt)
- [Pytest screenshot](reports/images/week-17/final-pytest.jpg)

## Instructor Review

The professor may:

- Approve the proposal.
- Request modifications.
- Recommend a different project scope.
- Recommend a different difficulty level.
- Request clarification of functions or architecture.

Students may revise their project during development, but significant changes must be documented.

---

## Development Schedule — Semester Weeks 10–17

## Week 10 — Proposal and Planning

Mandatory:

- Fork repository.
- Define project topic.
- Choose difficulty level.
- Write problem statement.
- Propose functions and tools.
- Create architecture diagram.
- Describe expected results.
- Submit evaluation plan.
- Submit milestones for semester Weeks 10–17.

Deliverable:

`reports/proposal.md`

## Week 11 — Initial LLM Integration

Mandatory:

- Set up development environment.
- Integrate LLM API or local model.
- Implement the first working request.
- Add basic documentation.
- Commit working code.

Deliverable:

Initial LLM-powered prototype.

## Week 12 — Core Functionality

Mandatory:

- Implement main project functions.
- Introduce structured outputs where relevant.
- Validate inputs and outputs.
- Add initial tests.
- Demonstrate useful functionality.

Deliverable:

Working core application.

## Week 13 — Tool Integration

D level:

- Improve application functionality.
- Improve validation.
- Add test coverage.

C level:

- Implement at least two tools.
- Implement LLM tool selection.
- Demonstrate actual tool execution.

A level:

- Implement at least three tools.
- Start multi-step orchestration.
- Define tool permission policies.

Deliverable:

Integrated functional prototype.

## Week 14 — Agent Workflow

D level:

- Complete application workflow.
- Improve usability and reliability.

C level:

- Complete tool-calling workflow.
- Implement tool error handling.

A level:

- Implement multi-step execution.
- Add execution state.
- Implement planning or conditional decisions.
- Define stopping conditions.
- Submit selected recent research paper.

Deliverable:

End-to-end workflow demonstration.

## Week 15 — Reliability and Guardrails

All levels:

- Add failure handling.
- Improve validation.
- Expand test coverage.

A level additionally:

- Implement guardrails.
- Add execution limits.
- Add action approval where applicable.
- Test unauthorized actions.
- Test recovery and stopping behavior.
- Add execution tracing.

Deliverable:

Reliability and guardrail test results.

## Week 16 — Evaluation and Improvement

Mandatory:

- Execute project test suite.
- Record test results.
- Analyze failures.
- Improve implementation.
- Update documentation.

A level:

- Complete all mandatory guardrail tests.
- Prepare research paper presentation.

Deliverable:

`reports/week-16.md` and evaluation results.

## Week 17 — Final Submission and Defense

Mandatory:

- Final source code.
- Final README.
- Complete test results.
- Final repository link.
- Final commit hash.
- Working demonstration.
- Technical defense.

A level additionally:

- Research paper presentation.
- Autonomous workflow demonstration.
- Guardrail challenge.

Deliverable:

Complete final project.

---

## Weekly Progress Reporting

Students submit a short weekly report.

File format:

`reports/week-NN.md`

## Template

```markdown
## Week N Progress Report

## Completed Work

Describe the work completed this week.

## Important Commits

- Commit hash:
- Description:
- Link:

## Current Functionality

What can the application do now?

## Problems Encountered

What failed or was difficult?

## Solutions

How were problems solved?

## What I Learned

Explain the technical concepts you learned this week.

## Next Week

What will you implement next?
```

Weekly reports must match actual repository activity.

A report without meaningful development does not automatically qualify the week as active.

---

## Development Consistency Coefficient

The project is intended to be developed continuously across semester Weeks 10–17, from 2 November through 22 December 2026. Week 17 is a shortened final reporting window.

A student who completes almost everything in a single week receives a lower development consistency coefficient.

## Coefficient Table

| Meaningful Active Weeks | Coefficient K |
|-------------------------|---------------|
| 8                       | 1.00          |
| 7                       | 0.95          |
| 6                       | 0.90          |
| 5                       | 0.85          |
| 4                       | 0.80          |
| 3                       | 0.70          |
| 2                       | 0.60          |
| 1                       | 0.50          |
| 0                       | 0.50          |

## Definition of an Active Week

An active week requires evidence of meaningful technical progress.

Evidence may include:

- Meaningful code changes.
- New working functionality.
- Tests.
- Bug fixes.
- Significant architecture improvements.
- Technical experiments.
- Documented engineering decisions.

Weekly reports support this evidence.

The professor may reject superficial or artificial commits.

Commit frequency alone is not sufficient.

## Late or Bulk Commits

A student who uploads an entire completed project in the final week may receive a coefficient of 0.50.

Artificially backdated commits do not establish legitimate weekly progress.

The instructor may account for approved absences, infrastructure outages, or other documented exceptional circumstances.

## Formula

```text
Adjusted Project Score = Raw Project Score × K
```

Example:

```text
Raw score = 90
Active weeks = 1
K = 0.50

Adjusted score = 45
```

The professor determines active weeks based on meaningful progress evidence.

---

## Optional Understanding Assessments

Weekly oral assessments are not mandatory for every student.

The professor may request an understanding assessment at any stage.

These checks verify that students understand the code, architecture, and technical decisions in their repositories.

## Triggers for Assessment

The professor may initiate a check when:

- A large quantity of code appears suddenly.
- A student cannot explain their implementation.
- The project changes dramatically without clear documentation.
- There is uncertainty about the student's contribution.
- The code appears inconsistent with the student's demonstrated knowledge.
- The professor wants to verify a difficult implementation.
- A student is randomly selected for verification.

## Initial Check

Typical duration: 3–5 minutes.

Example questions:

1. What does this function do?
2. Why did you implement it this way?
3. What happens when the API fails?
4. How is this tool selected?
5. What data does the agent store?
6. How does the agent know when to stop?
7. What part of the implementation was most difficult?

## Escalated Assessment

If understanding remains unclear, the professor may require a deeper assessment.

Possible tasks:

- Explain a specific code section.
- Trace data through the application.
- Debug a small problem.
- Modify a function.
- Add a simple feature.
- Explain an error log.
- Demonstrate a failed test and its correction.

## Assessment Outcomes

Possible outcomes:

- Understanding demonstrated.
- Further explanation required.
- Follow-up demonstration required.
- Relevant technical contribution requires reassessment.

There is no automatic grade penalty for being selected.

An unsuccessful check may affect the evaluation of the relevant technical contribution, according to the published rubric.

The professor records the reason and result of escalated assessments.

---

## Final Grading

Project grades depend on demonstrated functionality, architecture, testing, and technical understanding.

The development consistency coefficient is applied to the project score.

## D-Level Rubric

| Component                        | Weight   |
|----------------------------------|----------|
| Working functionality            | 40%      |
| LLM integration and architecture | 20%      |
| Testing and reliability          | 20%      |
| Documentation and final defense  | 20%      |
| **Total**                        | **100%** |

## C-Level Rubric

| Component                       | Weight   |
|---------------------------------|----------|
| Working functionality           | 35%      |
| Tool-calling architecture       | 25%      |
| Testing and reliability         | 20%      |
| Documentation and final defense | 20%      |
| **Total**                       | **100%** |

## A-Level Rubric

| Component                              | Weight   |
|----------------------------------------|----------|
| Working functionality                  | 30%      |
| Autonomous architecture and guardrails | 25%      |
| Testing and reliability                | 20%      |
| Documentation and final defense        | 15%      |
| Recent research paper presentation     | 10%      |
| **Total**                              | **100%** |

## Final Grade Formula

```text
Final Project Score = Rubric Score × K
```

Where:

- Rubric Score is between 0 and 100.
- K is the development consistency coefficient.

Example:

```text
A-level project

Functionality: 27/30
Architecture: 23/25
Testing: 17/20
Defense: 13/15
Paper: 9/10

Raw score = 89

Active weeks = 7
K = 0.95

Final score = 84.55
```

## Level Eligibility

The instructor determines the highest level demonstrated by the submitted implementation.

If a student selects A level but does not demonstrate its mandatory capabilities, the instructor may reassess the project against C-level criteria.

Similarly, a project missing essential C-level requirements may be evaluated as D level.

A student's declared level does not guarantee that level's recognition.

If the institution requires different maximum grades for different difficulty levels, those limits must be published before students select their projects.

No additional level-based grade ceiling is assumed in this specification.

---

## Final Demonstration

Every student must demonstrate their project.

Suggested duration: 10 minutes per student.

| Activity                 | Duration  |
|--------------------------|-----------|
| Working demonstration    | 3 minutes |
| Architecture explanation | 2 minutes |
| Unseen test              | 3 minutes |
| Questions                | 2 minutes |

A-level research paper presentations require an additional 5–7 minutes.

## Unseen Tests

The professor may provide a new request that was not included in the student's prepared demonstration.

### D Level

Example:

- Unexpected input.
- Invalid output.
- API failure.

### C Level

Example:

- Request requiring a different tool.
- Invalid tool arguments.
- Missing external information.

### A Level

Example:

- Multi-step task with missing information.
- Failed intermediate tool call.
- Unauthorized action attempt.
- Prompt injection.
- Execution limit challenge.

Students must explain their agent's behavior.

A recorded video alone is not sufficient evidence of full functionality.

---

## Submission Requirements

Every student must submit:

1. GitHub repository fork link.
2. Final commit hash.
3. Source code.
4. Setup and execution instructions.
5. Required weekly progress reports.
6. Test cases.
7. Test results.
8. Architecture explanation.
9. Final demonstration.
10. Statement describing the use of AI coding assistants.

C-level students additionally submit:

- Tool definitions.
- Tool execution examples.
- Tool selection evidence.

A-level students additionally submit:

- Agent state and execution design.
- Complete multi-step execution trace.
- Guardrail implementation.
- Guardrail test results.
- Recent scientific paper link.
- Paper presentation.

## Security Requirements

Students must not commit:

- API keys.
- Passwords.
- Access tokens.
- Private credentials.
- Personal data without authorization.

Use environment variables and example configuration files.

Include `.env` in `.gitignore`.

Students are responsible for controlling any external actions performed by their agents.

---

## AI Coding Assistant Policy

Students may use AI coding assistants, including:

- ChatGPT
- Codex
- Claude Code
- GitHub Copilot
- Other equivalent tools

Using AI coding tools is allowed and encouraged.

However, students are responsible for:

1. Understanding their implementation.
2. Testing generated code.
3. Correcting errors.
4. Explaining technical decisions.
5. Demonstrating actual functionality.
6. Following security requirements.

Students must disclose how they used AI assistance.

The professor may request additional explanations or modifications to verify understanding.

Code generation alone is not sufficient evidence of mastery.

---

## Repository automation

Node.js 22 or later is required for these checks. Your application may use any language, framework, or model provider. No external npm dependencies are needed.

- `npm test`: exercise the starter utilities. Add tests for your actual project separately.
- `npm run validate`: check submitted and past-due reports. The unchanged instructor repository keeps its blank templates. Student forks must complete reports after their dated windows. This is a completeness check, not a grade.
- `npm run proposal`: require all proposal sections and a D/C/A level.
- `npm run report -- 10`: require all sections in the semester Week 10 report (use 10–17).
- `npm run activity`: print commit evidence grouped by semester week. Inherited commits, backdated timestamps, or trivial changes do not establish meaningful work. The professor verifies active weeks.

The workflow can also be run manually with a required semester week, requiring reports through that week. It uses read-only repository permissions and needs no API keys. Submitted reports should replace every TODO; blank future templates are expected.

## Grade preview

`npm run grade -- /absolute/path/to/private-input.json` previews the published formula. Keep grade inputs and outputs outside the repository.

Anonymous example input:

```json
{"level":"A","scores":{"functionality":27,"architecture":23,"testing":17,"defense":13,"paper":9},"verifiedActiveWeeks":7}
```

The component values are earned marks, not percentages. Maximum marks are D: 40/20/20/20; C: 35/25/20/20; A: 30/25/20/15/10. The example returns raw 89, coefficient 0.95, adjusted 84.55. The project's recorded 40% course weight is separate.

The professor determines the demonstrated level and meaningful weeks. A documented exception can be previewed by adding `"override":{"coefficient":1,"reason":"Instructor-reviewed documented exception"}`. The calculator preserves the stated reason; it does not approve it, record a grade, or publish anything.


## Diagnostic exercises


60 minutes, 30 points: D, C, A each 20 minutes and 10 points. Each exercise has its own run(input, dependencies) function and can be attempted independently. The diagnostic tasks and scoring follow below.

The instructor supplies a configured model adapter or injected mock client; the data and dispatcher are already provided. Do not spend examination time obtaining credentials. Example invocation after implementation: `node --input-type=module -e "import('./diagnostic/d-level.mjs').then(async m => console.log(await m.run()))"`. The deliberately incomplete exercises are excluded from starter CI.

The course dates and S001 identifier here are synthetic diagnostic fixtures, not real student records or the course calendar. Model selection of tools must be genuine; hard-coded routing does not satisfy the requirement. No solutions are distributed.


## Diagnostic Examination

## Purpose

The diagnostic examination determines which difficulty level is appropriate for each student.

It evaluates practical programming and AI engineering skills.

The examination does not restrict students from choosing a more difficult project.

## Format

**Duration:** 60 minutes  
**Maximum score:** 30 points

| Section | Duration | Points |
|---|---|---|
| D-level tasks | 20 minutes | 10 |
| C-level tasks | 20 minutes | 10 |
| A-level tasks | 20 minutes | 10 |

Each section should be independently executable using prepared starter code.

Students may use provided documentation and API references.

The instructor should use mock tools and prepared datasets to make assessment reproducible.

## D-Level Diagnostic Task

### Task: Structured Quiz Generator

Implement an LLM-powered quiz generator.

Input:

```json
{
  "topic": "Machine Learning",
  "difficulty": "medium",
  "question_count": 3
}
```

Expected output:

```json
{
  "topic": "Machine Learning",
  "questions": [
    {
      "question": "What is overfitting?",
      "options": [
        "Option A",
        "Option B",
        "Option C",
        "Option D"
      ],
      "correct_index": 1,
      "explanation": "Explanation"
    }
  ]
}
```

### Requirements

1. Call an LLM using an API.
2. Construct an appropriate prompt.
3. Request structured JSON output.
4. Validate the result.
5. Handle invalid or missing output.

### Grading

| Criterion | Points |
|---|---|
| LLM API integration | 2 |
| Prompt and schema | 3 |
| JSON parsing and validation | 3 |
| Error handling | 2 |
| **Total** | **10** |

## C-Level Diagnostic Task

### Task: Course Information Agent

Students receive a predefined tool:

```python
COURSES = {
    "AI101": {
        "title": "Artificial Intelligence",
        "credits": 5,
        "exam_date": "2026-12-15"
    },
    "ML201": {
        "title": "Machine Learning",
        "credits": 6,
        "exam_date": "2026-12-18"
    }
}

def get_course_info(course_id):
    return COURSES.get(
        course_id,
        {"error": "Course not found"}
    )
```

Build an LLM application that decides when to call this function.

Example requests:

- When is the AI101 exam?
- How many credits does ML201 have?
- What is the exam date for CS999?

### Requirements

1. Register the function as an LLM tool.
2. Allow the LLM to select the function.
3. Execute the requested function.
4. Return the tool result to the LLM.
5. Generate a correct answer.
6. Handle invalid course identifiers.

Hard-coded text matching does not satisfy the tool-selection requirement.

### Grading

| Criterion | Points |
|---|---|
| Tool schema | 3 |
| Tool execution | 3 |
| Correct use of results | 2 |
| Error handling | 2 |
| **Total** | **10** |

## A-Level Diagnostic Task

### Task: Multi-Step Academic Agent

Students receive these mock tools:

```python
def get_student_courses(student_id):
    return ["AI101", "ML201"]

def get_course_deadlines(course_id):
    deadlines = {
        "AI101": ["2026-12-10", "2026-12-15"],
        "ML201": ["2026-12-12", "2026-12-18"]
    }
    return deadlines.get(course_id, [])
```

Build an agent that responds to:

> Find all deadlines for student S001 and generate a chronological study plan.

### Requirements

1. Retrieve the student's courses.
2. Retrieve deadlines for each course.
3. Combine the results.
4. Sort deadlines chronologically.
5. Generate a study plan.
6. Handle tool failures.
7. Stop execution when the goal is completed or cannot be completed.

The instructor provides a scaffold containing the LLM client and tool dispatcher.

### Grading

| Criterion | Points |
|---|---|
| Dependent tool coordination | 3 |
| Intermediate result handling | 2 |
| Correct result aggregation | 2 |
| Failure handling | 2 |
| Stop condition | 1 |
| **Total** | **10** |

## Recommended Placement

| Diagnostic result | Recommended level |
|---|---|
| D ≥ 6, C ≥ 7, A ≥ 7 | A |
| D ≥ 6, C ≥ 6 | C |
| Otherwise | D |

These are preliminary thresholds and may be adjusted after reviewing results.

Students choose their final project level independently.

---

## Starter examples


The utilities in guardrails.mjs illustrate checks outside the LLM. They are not a complete agent, provider adapter, or diagnostic solution. Adapt them to your own domain and add application tests. Trace only observable actions and concise summaries; never log secrets or private reasoning. Do not execute model-supplied arbitrary code.

The example tests exercise starter utilities; they do **not** count as your project’s required 5/8/12 test cases. Implement your own provider adapter and application tests. The diagnostic exercises intentionally contain TODOs and are excluded from CI.

## Assessment principles


The course evaluates five main outcomes:

1. **Implementation:** Can the student build a functional LLM application or agent?
2. **Engineering:** Can the student design appropriate tools, workflows, and architecture?
3. **Reliability:** Can the system handle unexpected inputs and failures?
4. **Understanding:** Can the student explain and modify their implementation?
5. **Consistency:** Has the student demonstrated meaningful development over time?

A-level projects add two further expectations:

6. **Controlled autonomy:** Can the agent pursue goals safely within explicit permissions and limits?
7. **Research literacy:** Can the student understand and explain a recent scientific contribution to LLMs or AI agents?

The objective is not to reward the largest application or the most complicated framework.

The objective is to develop students who can design, implement, evaluate, and understand useful AI systems.
