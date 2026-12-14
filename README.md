# Autonomous Agent Harness for Physical-Engineering's Last Exam (PLE)

An autonomous AI agent harness built for the [Google – Agent Harness on Physical-Engineering's Last Exam](https://www.kaggle.com/competitions/physical-engineerings-last-exam) benchmark. This system wraps foundation language models in an iterative execution, verification, and tool-use loop capable of solving multi-step **structural, civil, electrical, and mechanical engineering** tasks from raw project workspaces.

---

## Overview

While frontier language models can answer isolated textbook questions, real-world physical engineering requires navigating multi-sheet technical drawings, specifications, spreadsheets, and 3D spatial constraints without introducing unit errors or physical clashes.

This harness bridges the gap between language reasoning and engineering execution by:
* **Workspace Navigation & Context Management:** Indexing and inspecting heterogeneous project files (PDFs, `.docx`, `.xlsx`, `.ifc`, and schematics) without overflowing model context limits.
* **Sandboxed Tool Execution:** Connecting the LLM to a containerized shell and domain tools via WebSockets so it can run calculations, parse tabular data, and generate verified engineering deliverables.
* **Verification & Pareto Efficiency:** Enforcing pre-submission checks on deliverable formats, units, and constraints while balancing task accuracy against token and compute cost.

---

## System Architecture

```text
┌─────────────────────┐      WebSocket       ┌──────────────────────────────┐
│   serve.py          │ ◄──────────────────► │  Containerized Task Env      │
│   └─ harness.py     │    (taskbridge.py)   │  • Project files & drawings  │
│      ├─ Context     │                      │  • Bash / Python runtime     │
│      ├─ Tool Loop   │                      │  • Output deliverable paths  │
│      └─ Verifier    │                      └──────────────────────────────┘
└─────────────────────┘
