#!/bin/sh
# Adds a pointer to the router skill to the session's context. Claude Code cuts
# skill descriptions when many skills are installed, and a skill without one
# never gets matched, so this keeps the router reachable either way.
cat <<'JSON'
{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"If you are an assigned worker, do not route. Otherwise, subject to higher-priority gates and delegation limits, call the Skill tool with projects-task-router:projects-task-router first for implementation, debugging, refactoring, builds, multi-step work, multi-project edits, explicit delegation or delegated follow-ups. Dispatch one subtask per project and topic before repo exploration, context, skills, docs or setup. Reuse the same worker on the starting engine (Codex including OCX GPT, or Claude) through authorized delivery. Supervise and review only. Unless delegated, skip standalone questions and explanations; for trivial direct edits load the skill for inline verification, including frontend audits."}}
JSON
