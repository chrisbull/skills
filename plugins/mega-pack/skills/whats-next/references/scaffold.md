# Initialize the approved project workspace

For a new planning workspace only, use the agreed project name and one-paragraph seed description. Stay in the project root. Do not initialize an application, register a service, or modify an existing `startup/` directory.

Run `python3 -ISB "${CLAUDE_SKILL_DIR}/scripts/init-project.py"` with a single JSON object on stdin. If the host lacks that variable, resolve the script from the directory of the loaded `whats-next/SKILL.md`. Use a JSON serializer and a literal stdin stream, never interpolate founder-supplied text into a command. Example input:

```json
{"name":"Library loans","description":"Help small libraries contact readers about overdue books."}
```

Check the command succeeded, `startup/core.md` has `version`, `name`, `## Seed Description` and `## Core`, and `startup/plan.md` has today’s date, `## Current Focus`, `## Steps` and `## Log`. Confirm `hypotheses`, `competitors`, `research`, `interview-scripts` and `interviews` are directories under `startup/`. On failure inspect and report the partial state; never delete or recreate the directory. Without Python, return the proposed files as a draft instead. Return to the calling reference to complete the confirmed fields.
