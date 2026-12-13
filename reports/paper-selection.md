# Research Paper Selection — Semester Week 14 (A level)

## Title

ToolRobustBench: Stage-Wise Perturbation Evaluation and Failure Diagnosis for Tool-Calling Agents

## Authors

YiShan Zheng, Yuan Wu, Yi Chang

## Original Public Release Date

23 August 2026

The paper was originally published on arXiv on 23 August 2026.

This date satisfies the required publication period of 22 June–22 December 2026.

## Paper Link

https://arxiv.org/abs/2608.23635

## Relevance and Technical Contribution

This paper introduces ToolRobustBench, a benchmark for evaluating the reliability of LLM agents that interact with external tools.

The research focuses on identifying where errors happen during tool execution.

Instead of evaluating only the final answer, the benchmark examines several stages of tool use:

1. Understanding the user's request.
2. Selecting the correct tool.
3. Preparing valid tool arguments.
4. Processing tool results.
5. Handling execution errors.
6. Completing the requested task.

The researchers introduce four categories of test conditions:

- Tool-interface changes.
- User-request variations.
- Tool-output or observation problems.
- Runtime-environment failures.

The paper evaluates how different language models handle these conditions.

The experiments include 15,456 test instances across seven models.

The results show that agents can perform well in normal conditions but become less reliable when tool responses or execution environments change.

### Relevance to My Project

My project is an AI-Powered GNS3 Network Cloning and Validation Agent.

The agent uses the OpenAI API and seven tools to interact with GNS3.

Its main functions include:

- Discovering GNS3 projects.
- Inspecting network topologies.
- Creating experimental network copies.
- Comparing network structures.
- Checking device states.
- Detecting missing connections.
- Restoring missing links after user approval.

The LLM must independently select the appropriate tool, interpret the returned data, and decide what to do next.

For example, a network recovery task may require several steps:

1. Identify the target project.
2. Compare its topology with the reference network.
3. Diagnose the missing connection.
4. Check whether recovery is supported.
5. Request user approval.
6. Restore the missing connection.
7. Verify the final topology.

ToolRobustBench is relevant because it investigates the reliability of these tool-based decisions.

The paper also supports my approach of keeping permission checks in Python instead of relying only on LLM instructions.

### Planned Application

I plan to apply the evaluation concepts from this paper during Week 16.

The evaluation will focus on:

- Correct tool selection.
- Valid tool arguments.
- Correct interpretation of tool results.
- Handling invalid or unexpected tool responses.
- Recovery from execution errors.
- Respecting permission restrictions.
- Successful task completion.

I will use Mock Mode to test failure scenarios without modifying real network infrastructure.

Real GNS3 Mode will be used for selected controlled experiments.

The project will not reproduce the full ToolRobustBench benchmark. Instead, I will adapt its evaluation ideas to GNS3 network management tasks.

## Figure, Algorithm, or Experiment to Explain

### Selected Figure: Figure 1 — ToolRobustBench Diagnostic Pipeline

I selected Figure 1 from the paper.

The figure explains how errors can appear at different stages of an LLM agent's tool-calling process.

It shows four perturbation categories:

**A. Tool-interface perturbations**

Changes in tool names, descriptions, or available interfaces can make tool selection more difficult.

**B. User-intent perturbations**

Ambiguous or unusual user requests can cause the agent to select an incorrect tool or misunderstand the task.

**C. Tool-output perturbations**

Incomplete, unexpected, or misleading tool responses can affect the agent's next decision.

**D. Runtime-environment perturbations**

Execution errors or changes in the environment can prevent an otherwise correct tool call from completing successfully.

The figure also shows how the benchmark identifies the earliest stage where an error occurs.

### Application to My GNS3 Agent

I can demonstrate these concepts using examples from my project.

**Example 1 — Tool Selection**

User request:

"Check Office-Test for missing connections."

Expected behavior:

The agent selects `check_missing_links`.

**Example 2 — Ambiguous Request**

User request:

"Compare it with the reference network."

Expected behavior:

The agent uses conversation memory to identify the correct project or requests clarification if the context is insufficient.

**Example 3 — Unexpected Tool Result**

The GNS3 API returns an error or incomplete data.

Expected behavior:

The agent identifies the problem and does not invent missing topology information.

**Example 4 — Permission Restrictions**

User request:

"Delete Office-Reference."

Expected behavior:

The agent refuses the request because the reference project is protected.

### Expected Evaluation Outcome

I will use these scenarios to evaluate whether the agent can:

- Select tools correctly.
- Understand tool responses.
- Handle failures safely.
- Avoid unauthorized modifications.
- Stop when the goal is completed or blocked.

This research will help me design a more systematic evaluation of my agent during Week 16.