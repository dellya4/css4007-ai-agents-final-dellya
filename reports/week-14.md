# Semester Week 14 Progress Report

## Completed Work

- Implemented read-only network diagnostic tools for GNS3 projects.
- Added `check_node_status()` to inspect device states.
- Added `check_missing_links()` to identify missing connections between reference and experimental topologies.
- Implemented `restore_missing_link()` for controlled network recovery.
- Integrated recovery functionality into the LLM tool-calling agent.
- Added user confirmation before modifying experimental networks.
- Implemented restrictions preventing unauthorized modifications to reference networks.
- Added prevention of repeated recovery attempts within the same user request.
- Implemented automatic topology verification after recovery.
- Successfully tested network recovery using the real GNS3 REST API.
- Tested refusal handling and additional recovery safety scenarios.

## Important Commits

The Week 14 implementation was divided into three commits:

1. `feat: add network diagnostics tools`
2. `feat: implement safe topology recovery`
3. `test: add recovery safety tests and Week 14 report`

## Current Functionality

The agent now supports seven model-callable tools:

| Tool | Purpose |
|---|---|
| `get_projects` | Retrieve GNS3 projects |
| `get_topology` | Inspect devices and connections |
| `duplicate_project` | Create an experimental project copy |
| `compare_topologies` | Compare reference and experimental topologies |
| `check_node_status` | Inspect device operational states |
| `check_missing_links` | Diagnose missing network connections |
| `restore_missing_link` | Restore one missing connection in an approved experimental copy |

The application continues to support both `mock` and `real` GNS3 modes.

The LLM independently selects the appropriate tools, analyzes results, and determines the next step.

Network modifications require explicit approval and are restricted by Python-side safety checks.

## Problems Encountered

### 1. Missing Network Connections

The experimental topology could contain missing links even when all devices existed.

The agent needed to identify the specific connection and determine whether it could be safely restored.

### 2. Preventing Unauthorized Network Changes

Allowing an LLM to modify GNS3 topology introduced the risk of unintended modifications.

The system needed to distinguish approved experimental projects from protected reference projects.

### 3. User Confirmation and Conversation Context

During testing, the agent initially requested approval in a text response rather than directly calling the confirmation-enabled recovery tool.

Because the current CLI starts a new agent history for each user request, a subsequent standalone `YES` was not associated with the earlier repair request.

### 4. Recovery Verification

A successful GNS3 API response alone was not sufficient to establish that the experimental topology matched the reference after repair.

## Solutions

### 1. Network Diagnostics

Implemented dedicated diagnostic functions to inspect device statuses and compare network connections.

### 2. Safe Recovery

Added a controlled recovery tool that checks the reference project, approved experimental project, missing connection, node identities, and port availability before creating a link.

The tool requires explicit user confirmation.

### 3. Confirmation Handling

Recovery confirmation is handled directly by the Python tool execution layer.

The agent instructions were refined to prefer confirmation-enabled tools instead of requesting approval through an unsupported multi-turn workflow.

Full conversation memory remains planned for a subsequent development stage.

### 4. Post-Recovery Validation

The system compares the experimental network with the reference after restoring the connection.

The LLM can independently perform an additional comparison to verify the result.

## Test Results

### Real GNS3 Recovery

The agent was tested using:

- Reference project: `Office-Reference`
- Experimental project: `Office-Test`
- Network: two VPCS devices and one Ethernet switch

The agent detected one missing connection:

`PC2 port 0 ↔ Switch1 port 1`

The user approved the recovery operation.

The `restore_missing_link` tool successfully created the missing Ethernet connection.

After recovery, `compare_topologies` returned:

- `match: true`
- `source_node_count: 3`
- `copy_node_count: 3`
- `source_link_count: 2`
- `copy_link_count: 2`
- No missing or extra nodes
- No missing or extra links

This confirmed that the structural topology matched the reference network after repair.

Ping connectivity was not automatically tested during this recovery scenario.

### Confirmation Declined

A second real-mode test was performed with the same missing connection.

The user entered `NO` at the repair confirmation prompt.

The tool returned `REPAIR_DECLINED`. No repair was performed, and the agent did not retry the modification within that request.

### Automated Testing

The automated test suite covers project discovery, topology validation, cloning, read-only diagnostics, recovery operations, and safety restrictions.

Additional safety tests cover invalid references, unknown projects, multiple missing connections, declined approval, and repeated recovery attempts.

The final pytest pass count should be recorded from the completed test run.

## What I Learned

I learned how to implement a controlled network recovery workflow using GNS3 REST API operations and LLM function calling.

I also learned why safety validation must be enforced in Python rather than relying only on the language model's instructions.

The recovery experiment demonstrated an agentic workflow involving tool selection, problem diagnosis, user approval, environment modification, and post-action verification.

Another important lesson was that conversation history and tool-level approval are separate concerns. The current system safely confirms individual changes, while cross-request memory remains a future improvement.

## Next Week

1. Implement session memory across user requests.
2. Add structured execution logging and run identifiers.
3. Track task states such as running, completed, failed, and cancelled.
4. Persist diagnostic and recovery results for later review.
5. Add report generation for agent execution histories.

## Evidence and Screenshots

### Network Diagnostics

The agent identifies a missing connection in the experimental topology.

![Missing Link Diagnosis](images/week-14/network-diagnostics.jpg)


### Successful Network Recovery

The agent restores the missing connection using the real GNS3 API.

![Recovery Execution](images/week-14/recovery-success.jpg)

### Post-Recovery Validation

The final comparison confirms that the reference and experimental topologies match.

![Recovery Validation](images/week-14/recovery-validation.jpg)

### Declined Recovery

The system rejects the modification after the user declines approval.

![Declined Recovery](images/week-14/recovery-declined.jpg)

### Automated Tests

All 38 tests passed successfully

![Automated Tests](images/week-14/pytest-results.jpg)

## Selected Recent Research Paper

**Title:** TPS-Bench: Evaluating AI Agents' Tool Planning & Scheduling Abilities in Compounding Tasks

**Authors:** Hanwen Xu, Xuyao Huang, Yuzhe Liu, Kai Yu, Zhijie Deng

**Year:** 2025

**Source:** https://arxiv.org/abs/2511.01527

### Research Summary

This paper introduces TPS-Bench, a benchmark designed to evaluate LLM agents that must plan and schedule multiple tool calls to complete complex tasks.

The research investigates tool selection, execution order, task completion, and efficiency in multi-tool agent workflows.

### Relevance to My Project

My project uses an LLM agent to interact with the GNS3 REST API through multiple tools.

The agent must select appropriate tools, interpret execution results, and determine the next action.

For example, network recovery involves discovering a project, diagnosing a topology mismatch, restoring a missing link after approval, and verifying the final network state.

The selected paper is relevant because it focuses on the planning and execution challenges of multi-tool agents.

### Planned Application

The research will inform the evaluation of my agent, especially:

- Tool selection and execution order.
- Successful completion of multi-step tasks.
- Number of tool calls required.
- Error handling during tool execution.
- Overall execution efficiency.

The implementation does not reproduce the TPS-Bench benchmark. Instead, its evaluation concepts will help design project-specific tests for GNS3 workflows.