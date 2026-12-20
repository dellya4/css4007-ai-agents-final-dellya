# Semester Week 17 Progress Report

## Completed Work

During Semester Week 17 (21–22 December 2026), I focused on final improvements, testing, documentation, and preparation for the defense of my AI-Powered GNS3 Network Agent.

The main goal was to complete the Advanced-level project and verify that the implemented features work correctly.

### 1. Persistent Experimental Project Registry

I completed the integration of a persistent registry for experimental GNS3 projects.

Previously, recovery permissions for new experimental projects had to be configured manually.

The new implementation automatically registers experimental copies created by the agent.

The registry is stored in:

`data/experimental_projects.json`

The main implementation is located in:

`GNS/project_registry.py`

The registry supports:

- Registering new experimental copies.
- Checking recovery permissions.
- Storing project information between application restarts.
- Rejecting unregistered projects.
- Revoking recovery permission.

The system still supports manually approved project IDs through `GNS3_RECOVERY_PROJECT_IDS`.

All network modifications remain protected by Python permission checks and explicit user confirmation.

### 2. Real GNS3 Integration Testing

I tested the complete workflow using the real GNS3 REST API.

The reference project was `Office-Reference`.

During testing, the agent successfully:

1. Retrieved available GNS3 projects.
2. Inspected network device states.
3. Rejected cloning after user confirmation was declined.
4. Rejected an invalid experimental project name.
5. Created a new experimental copy called `Office-PC-club`.
6. Automatically registered the new project.
7. Compared network topologies.
8. Detected a missing Ethernet connection.
9. Requested user approval for recovery.
10. Restored the missing connection.
11. Verified that the experimental topology matched the reference.

The missing connection was:

`PC2:0 <-> Switch1:1`

After recovery, the final comparison returned:

```json
{
  "match": true,
  "source_node_count": 3,
  "copy_node_count": 3,
  "source_link_count": 2,
  "copy_link_count": 2
}
```

**Result: PASSED**

The experiment confirmed that the agent can detect and restore one supported missing connection in a real GNS3 project.

The verification checks structural topology matching, not actual packet connectivity.

### 3. Safety and Guardrail Verification

I verified the main safety mechanisms of the agent.

The project includes checks for:

- Prompt injection attempts through untrusted tool output.
- Repeated tool failures.
- Maximum execution steps.
- User confirmation refusal.
- Unauthorized network modifications.
- Protection of the reference project.
- Unsupported recovery operations.
- Invalid project names.
- Experimental project registration permissions.

The agent uses Python-level restrictions instead of relying only on LLM instructions.

Network cloning and recovery require explicit user approval.

### 4. Final Automated Testing

I executed the complete Python test suite.

Command:

```bash
python -m pytest -v
```

Recorded result:

```text
125 passed in 3.40s
```

All 125 tests passed successfully.

The test suite includes functional tests, integration tests, evaluation tests, and safety tests.

The complete test output is saved in:

`reports/pytest-final.txt`

### 5. Final Documentation

I completed and reviewed the main project documentation.

The updated documentation includes:

- Final project functionality.
- System architecture.
- Setup and execution instructions.
- Evaluation results.
- Security mechanisms.
- Experimental Project Registry.
- Testing evidence.
- Project limitations.
- AI assistance disclosure.

The main documents are:

- `README.md`
- `reports/final-report.md`
- `reports/week-16.md`
- `reports/pytest-final.txt`

I also prepared two presentations for the final defense:

1. AI Agent Architecture Presentation.
2. ToolRobustBench Research Paper Presentation.

The presentations will be submitted with the final project materials.

## Important Commits

The following commits contain important work completed during the final development stage.

**Commit 1 — Persistent Experimental Project Registry**

- Commit: `3a983551303f`
- Description: Implemented persistent registration and permission checks for experimental GNS3 projects.
- Link: https://github.com/dellya4/css4007-ai-agents-final-dellya/commit/3a983551303f

**Commit 2 — Final Report and Documentation**

- Commit: `d31a96e650bb`
- Description: Completed the final report and updated project documentation.
- Link: https://github.com/dellya4/css4007-ai-agents-final-dellya/commit/d31a96e650bb

**Commit 3 — Final Automated Test Results**

- Commit: `149ac8b26d27`
- Description: Saved the final pytest results and testing evidence.
- Link: https://github.com/dellya4/css4007-ai-agents-final-dellya/commit/149ac8b26d27

These commits document the final development work and preparation for submission.

## Current Functionality

The final application supports seven LLM-callable tools:

1. `get_projects` — lists available GNS3 projects.
2. `get_topology` — retrieves network devices and connections.
3. `duplicate_project` — creates an experimental project copy.
4. `compare_topologies` — compares two network topologies.
5. `check_node_status` — checks device states.
6. `check_missing_links` — identifies missing connections.
7. `restore_missing_link` — restores one supported missing connection after approval.

The system also includes:

- Autonomous tool selection.
- Multi-step execution.
- Mock Mode and Real GNS3 Mode.
- Session Memory.
- Execution State and Task Tracking.
- SQLite Execution Logging.
- Markdown Report Generation.
- Persistent Experimental Project Registry.
- Python-level Guardrails.
- Human Approval.
- Execution Limits.
- Automated Evaluation Framework.

The agent can inspect network projects, create experimental copies, identify structural differences, and perform controlled recovery.

The reference network remains protected by application-level permission checks.

## Problems Encountered

### 1. Experimental Project Permissions

Previously, newly created experimental copies required manual configuration before recovery was allowed.

This made repeated testing less convenient.

### 2. Network State Changes Between Requests

During Real GNS3 testing, the network topology was modified between user requests.

In one case, the agent repeated a previous successful comparison without performing a new tool call.

A later direct topology check detected a missing connection.

This demonstrated that Session Memory contains previous observations but does not automatically reflect the current state of GNS3.

### 3. User Confirmation and Execution Status

During testing, the agent correctly blocked cloning when the user declined confirmation.

However, the refusal was initially recorded as `FAILED` instead of `CANCELLED` because the returned error code was not included in the TaskTracker cancellation list.

## Solutions

### 1. Automatic Project Registration

I implemented a JSON-based registry that stores experimental projects created by the agent.

The registry works together with the existing manual permission configuration.

### 2. Improved Understanding of Data Freshness

I identified the importance of distinguishing previous conversation context from current network observations.

A new GNS3 tool call is required to verify the current state after network changes.

The agent should not present an earlier comparison as a new verification.

### 3. Execution Status Consistency

I reviewed the cancellation logic and identified the need to recognize `CONFIRMATION_DECLINED` as a cancelled operation.

This keeps task statuses consistent with user actions.

### 4. Final Verification

I reviewed the successful recovery workflow and confirmed that the tool performs structural verification after restoring a missing connection.

I also completed the automated test suite and saved its output for the final defense.

## What I Learned

During the final development stage, I improved my understanding of several important concepts.

**1. Persistent State**

I learned how a local JSON registry can store project permissions between application restarts.

**2. Controlled Autonomy**

I learned that an AI agent should make decisions independently, while sensitive operations must be controlled by application code.

**3. Session Memory vs. Current State**

I learned that conversation memory and live network state are different.

Previous observations may become outdated when the environment changes.

**4. Error Handling**

I learned why it is important to distinguish failed operations from operations cancelled by the user.

**5. Result Verification**

I learned that a successful tool call is not enough to prove that a task was completed correctly.

The application should verify important results.

**6. Automated Testing**

I improved my understanding of unit tests, integration tests, guardrail tests, and scenario-based evaluation.

## Next Week

This is the final reporting week of the project.

The remaining work is to:

- Submit the final presentations.
- Complete the final repository review.
- Confirm that all required reports are available.
- Record the final commit hash.
- Demonstrate the project during the final defense.

The project will also serve as a foundation for future work on cybersecurity digital twins for small enterprise networks.