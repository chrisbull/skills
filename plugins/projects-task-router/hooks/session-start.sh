#!/bin/sh
# Adds a pointer to the router skill to the session's context. Claude Code cuts
# skill descriptions when many skills are installed, and a skill without one
# never gets matched, so this keeps the router reachable either way.
cat <<'JSON'
{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"projects-task-router is installed. For multi-project changes (even tiny edits), multi-step implementation, debugging, refactoring, builds or delegated follow-ups, call the projects-task-router skill first. Reuse workers by project and topic on the starting engine: Codex (including OCX GPT) or Claude. Do not route if you are an assigned worker. Skip standalone questions and small isolated edits in one project."}}
JSON
