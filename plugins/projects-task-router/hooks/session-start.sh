#!/bin/sh
# Adds a pointer to the router skill to the session's context. Claude Code cuts
# skill descriptions when many skills are installed, and a skill without one
# never gets matched, so this keeps the router reachable either way.
cat <<'JSON'
{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"projects-task-router is installed. For multi-step implementation, debugging, refactoring, builds or follow-ups on delegated topics, call the projects-task-router skill first. Reuse the topic’s worker and keep the starting engine: Codex (including OCX GPT) or Claude. Skip standalone questions and small isolated edits."}}
JSON
