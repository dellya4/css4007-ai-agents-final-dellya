# Semester Week 12 Progress Report

## Completed Work

- Created a reference network in GNS3 named `Office-Reference`.
- Added two VPCS devices (`PC1`, `PC2`) and one Ethernet switch (`Switch1`).
- Configured IP addresses and successfully tested connectivity between PC1 and PC2 using ping.
- Implemented `gns3_client.py` to communicate with the real GNS3 REST API.
- Configured HTTP Basic Authentication for the local GNS3 server.
- Connected the existing LLM agent to real GNS3 project and topology data.
- Implemented two operating modes: `mock` and `real`.
- Added mode selection using the `GNS3_MODE` environment variable.
- Optimized topology responses by removing unnecessary GNS3 metadata.
- Updated the agent instructions to correctly identify real and simulated data.
- Successfully tested the agent in both operating modes.

## Important Commits

The Week 12 implementation and documentation will be included in one commit.

Commit hash: To be added after committing.

## Current Functionality

The application now supports two operating modes:

- **Mock mode:** The agent uses predefined GNS3 project and topology data for testing.
- **Real mode:** The agent retrieves actual projects, devices, and connections through the GNS3 REST API.

The LLM independently selects the appropriate tools based on the user's request and previous tool results.

The following tools are currently available:

- `get_projects()` — retrieves available GNS3 projects.
- `get_topology(project_id)` — retrieves devices, their status, and network connections.

During testing, the agent successfully retrieved the `Office-Reference` topology in both modes.

The real GNS3 topology contained three devices and two network links.

## Problems Encountered

**1. GNS3 API authentication error**

Initial attempts to connect to the GNS3 REST API returned HTTP 401 Unauthorized errors.

The problem occurred because the local GNS3 server was password-protected and required its own credentials.

**2. Incorrect data source description**

After connecting to the real GNS3 server, the agent continued describing the topology as mock data.

**3. Excessive API response data**

The original GNS3 API responses contained unnecessary information, including device metadata, file paths, console settings, and interface details.

This made tool outputs unnecessarily large and increased token usage.

## Solutions

**1. Authentication**

Configured the correct GNS3 server username and password using environment variables and HTTP Basic Authentication.

**2. Data source identification**

Implemented `GNS3_MODE` with two available values: `mock` and `real`.

Updated the system prompt so the agent correctly identifies the active data source.

**3. Response optimization**

Modified `get_topology()` to return only essential information:

- Device IDs and names.
- Device types and statuses.
- Network connections and port numbers.
- Total number of nodes and links.

This makes the results easier to analyze and reduces unnecessary data sent to the LLM.

## What I Learned

I learned how to connect a Python application to the GNS3 REST API and configure authentication.

I also learned how to separate simulated and real data sources without changing the main agent workflow.

Another important lesson was how to optimize tool outputs to reduce token consumption and improve the clarity of LLM responses.

The tests demonstrated that the LLM can dynamically select tools, process their results, and generate responses based on the current network data.

## Next Week

1. Implement automatic project duplication using GNS3 REST API.
2. Add the `duplicate_project()` tool to the AI agent.
3. Implement `compare_topologies()` to validate cloned networks.
4. Add safety checks to protect the original reference network.
5. Test multi-step workflows for cloning and validation.
6. Improve error handling for failed project duplication.

## Evidence and Screenshots

### 1. Reference Network Topology

The `Office-Reference` network contains two VPCS devices and one Ethernet switch.

![Reference Network Topology](images/week-12/topology.jpg)

### 2. Connectivity Test

A successful ping test confirmed connectivity between PC1 and PC2.

![Connectivity Test](images/week-12/ping_PC1.jpg)

### 3. Real GNS3 API Integration

The AI agent independently selected `get_projects` and `get_topology` and successfully retrieved real GNS3 data.

![Real GNS3 API Test](images/week-12/res1.jpg)

### 4. Mock Mode Test

The agent successfully retrieved simulated network information and correctly identified the mock data source.

![Mock Mode Test](images/week-12/res2.jpg)