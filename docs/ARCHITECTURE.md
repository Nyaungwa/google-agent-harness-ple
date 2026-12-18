# Architecture

This repository implements an evaluation server for the Google Physical-Engineering's Last Exam (PLE) harness competition. During evaluation, the grader connects to this server over WebSocket per task, forwards task instructions, and relays file and shell operations back to the isolated task container.

## Runtime Flow

```text
Grader <--WebSocket--> serve.py --> harness.solve() (harness.py)
                                        |
                             launches Pi agent with task-tools.ts
                                        |
         Pi <--> model endpoint (competition proxy or local API)
         Pi tool calls --> taskbridge.py relay --> grader --> task container
