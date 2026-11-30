# Semester Week 13 Progress Report

## Completed Work

- Implemented automatic GNS3 project duplication using the REST API.
- Successfully created an experimental copy of the `Office-Reference` network.
- Verified that the cloned network preserved its devices, connections, and VPCS IP configurations.
- Successfully tested connectivity between the cloned VPCS devices using ping.
- Added `duplicate_project()` and `compare_topologies()` as model-callable tools.
- Implemented topology comparison based on device names, types, connections, and port numbers.
- Added cloning support for both `mock` and `real` modes.
- Implemented user confirmation before creating experimental copies.
- Added restrictions to protect the reference network and limit cloning attempts.
- Tested the AI agent with successful cloning, rejected confirmation, nonexistent projects, and topology mismatches.
- Added automated tests for cloning, topology validation, and security.

## Important Commits

The Week 13 implementation was divided into three commits:

1. `feat: implement safe GNS3 project duplication`
2. `feat: add agent-driven cloning and topology validation`
3. `test: add security tests and Week 13 documentation`

## Current Functionality

The AI agent currently supports four model-callable tools:

| Tool | Purpose |
|---|---|
| `get_projects` | Retrieve available GNS3 projects and their IDs |
| `get_topology` | Retrieve network devices, their statuses, and connections |
| `duplicate_project` | Create an experimental copy of the approved reference network |
| `compare_topologies` | Compare the reference network with its copy and identify structural differences |

The LLM dynamically selects tools based on user requests and previous tool results.

The agent can now:

1. Identify a reference project.
2. Request approval before cloning.
3. Create an experimental copy.
4. Compare the original and cloned network topologies.
5. Identify missing or additional nodes and connections.
6. Report validation results and explain detected differences.

The application supports both simulated and real GNS3 environments.

## Problems Encountered

**1. Connecting new tools to the existing agent**

The new cloning and comparison functions needed to work with the existing LLM tool-calling architecture without introducing a fixed execution sequence.

**2. Comparing cloned networks**

GNS3 assigns identifiers to devices and links. Direct comparison of these identifiers is not suitable for validating copied networks.

**3. Preventing unintended modifications**

The agent needed restrictions to prevent unauthorized cloning, repeated operations, and accidental modifications to the reference network.

**4. Testing different network states**

The application needed to distinguish between a correctly cloned network and a copy containing missing connections.

## Solutions

**1. Dynamic tool integration**

Registered `duplicate_project` and `compare_topologies` as model-callable tools. The LLM selects operations dynamically and analyzes the returned results before continuing.

**2. Topology normalization**

Implemented topology comparison using device names, device types, and network connections instead of relying on GNS3-generated UUIDs.

**3. Safety controls**

Added source-project restrictions, explicit user confirmation, project-name validation, and limits on cloning attempts.

The application does not provide tools for deleting projects or modifying the reference topology.

**4. Controlled testing**

Tested the agent in both `mock` and `real` modes. Modified an experimental copy to introduce a missing connection and verified that the agent identified the mismatch.

## Test Results

### Agent Integration Tests

| Test Scenario | Expected Result | Observed Result |
|---|---|---|
| Mock project cloning | Create an experimental copy | Passed |
| Mock topology comparison | Matching nodes and links | Passed |
| Cloning confirmation declined | Do not create a copy | Passed |
| Nonexistent project | Report that the project is unavailable | Passed |
| Real GNS3 project cloning | Create a separate project | Passed |
| Real topology comparison | Return `match: true` | Passed |
| Missing connection | Identify the missing link | Passed |

### Real GNS3 Validation

The reference project contained:

- 3 nodes: PC1, PC2, and Switch1.
- 2 Ethernet connections.

The successfully cloned project contained the same number of nodes and links.

The agent returned:

- `match: true`
- `source_node_count: 3`
- `copy_node_count: 3`
- `source_link_count: 2`
- `copy_link_count: 2`

After removing one connection from the experimental copy, the agent returned `match: false` and identified the missing connection between PC1 port 0 and Switch1 port 0.

### Automated Tests

The complete test suite contains 20 automated tests:

- 7 cloning and topology validation tests.
- 5 existing mock GNS3 and tool execution tests.
- 8 security tests.

All 20 tests passed successfully.

The tests cover project duplication, topology comparison,
invalid project IDs, unauthorized tool calls, user confirmation,
clone attempt limits, and missing network connections.

## What I Learned

I learned how to integrate state-changing GNS3 operations into an LLM agent using function calling.

I also learned why network topology validation should compare logical structures rather than project-specific identifiers.

This week demonstrated how the LLM can select a sequence of tools, receive real API results, and adjust its response based on the outcome.

I also learned how to implement safety controls in Python so that security restrictions do not depend only on the LLM following instructions.

## Next Week

1. Improve agent adaptation when cloning or validation fails.
2. Add more detailed execution logging and task-state tracking.
3. Improve error handling for GNS3 API failures.
4. Add additional validation checks for experimental network readiness.
5. Extend safety testing for unexpected tool calls and repeated operations.

## Evidence and Screenshots

### 1. AI Agent Cloning

The agent selected the cloning tool and created an experimental copy after user confirmation.

![AI Agent Cloning](images/week-13/agent-cloning.jpg)

### 2. Successful Topology Comparison

The agent verified that the cloned and reference networks had matching devices and connections.

![Topology Comparison](images/week-13/topology-comparison.jpg)

### 3. Cloned Network in GNS3

The experimental network was created as a separate GNS3 project.

![Cloned Network](images/week-13/cloned-network.jpg)

### 4. Missing Connection Detection

The agent successfully identified a missing connection in the experimental topology.

![Missing Link Detection](images/week-13/missing-link.jpg)

### 5. Confirmation Declined

The agent did not create a copy after the user rejected the confirmation request.

![Confirmation Declined](images/week-13/confirmation-declined.jpg)

### 6. Automated Testing

Automated tests were used to verify the cloning functions, topology comparison, and safety controls.

![Pytest Results](images/week-13/pytest-results.jpg)
