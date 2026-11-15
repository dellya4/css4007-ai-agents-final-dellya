# Semester Week 11 Progress Report

## Completed Work

- Integrated OpenAI API into the Python application.
- Implemented an initial AI agent using function calling.
- Created two model-callable tools: `get_projects` and `get_topology`.
- Added mock GNS3 data for testing without a real GNS3 server.
- Implemented a multi-step agent loop with dynamic tool selection.
- Added basic error handling, tool restrictions, and execution limits.
- Successfully tested four agent interaction scenarios.

## Important Commits

- Initial LLM integration and mock GNS3 tools.

## Current Functionality

The agent can receive user requests, independently select Python tools, analyze their results, and decide whether additional tool calls are required.

The agent currently supports:
- Listing available mock GNS3 projects.
- Retrieving nodes and connections for a selected project.
- Handling requests for nonexistent projects.
- Rejecting unsupported project deletion requests.

The application currently uses simulated GNS3 data rather than a real GNS3 server.

## Problems Encountered

The main challenge was ensuring that the application behaved as a real AI agent instead of following a fixed sequence of Python functions.

Another challenge was handling unknown projects and unsupported operations.

## Solutions

Implemented a multi-step LLM tool-calling loop where the model dynamically selects tools based on the request and previous tool outputs.

Added an allowlist of permitted tools, input validation, and execution limits.

Tested the agent with four scenarios, all of which produced the expected behavior.

## What I Learned

I learned how to integrate OpenAI API with Python functions using function calling.

I also learned how an AI agent can make decisions based on previous tool results and choose different actions depending on the situation.

## Next Week

1. Install and configure GNS3.
2. Create a small reference network.
3. Connect Python tools to the real GNS3 REST API.
4. Retrieve real projects and network topologies.
5. Begin implementing project cloning and topology validation.