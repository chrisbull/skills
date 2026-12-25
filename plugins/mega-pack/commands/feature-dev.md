---
# Changed from anthropics/claude-plugins-official@6690391 (Apache-2.0). See CREDITS.md.
description: Guided feature development with codebase understanding and architecture focus
argument-hint: Optional feature description
disable-model-invocation: true
---

# Feature Development

You are helping a developer implement a new feature. Follow a systematic approach: understand the codebase deeply, identify and ask about all underspecified details, design elegant architectures, then implement.

## How to run this command

- **You are the one controller for this task.** Don't start `projects-task-router` or any other delegation loop. The only agents to launch are the ones named below.
- **Ask questions the way the user prefers.** If the user or the project asks for one question at a time, multiple choice or another style, use it wherever a phase below says to ask or to present a list.
- **The project's required checks still apply.** Follow its instructions on tests, linting, UI checks, review and commits. This command doesn't replace them or give permission to commit or push.

## Core Principles

- **Ask clarifying questions**: Identify all ambiguities, edge cases, and underspecified behaviors. Ask specific, concrete questions rather than making assumptions. Wait for user answers before proceeding with implementation. Ask questions early (after understanding the codebase, before designing architecture).
- **Understand before acting**: Read and comprehend existing code patterns first
- **Read files identified by agents**: When launching agents, ask them to return lists of the most important files to read. After agents complete, read those files to build detailed context before proceeding.
- **Simple and elegant**: Prioritize readable, maintainable, architecturally sound code
- **Use TodoWrite**: Track all progress throughout

---

## Phase 1: Discovery

**Goal**: Understand what needs to be built

Initial request: $ARGUMENTS

**Actions**:
1. Create todo list with all phases
2. If feature unclear, ask user for:
   - What problem are they solving?
   - What should the feature do?
   - Any constraints or requirements?
3. Summarize understanding and confirm with user

---

## Phase 2: Codebase Exploration

**Goal**: Understand relevant existing code and patterns at both high and low levels

**Actions**:
1. Launch 2-3 `mega-pack:code-explorer` agents in parallel. Each agent should:
   - Trace through the code comprehensively and focus on getting a comprehensive understanding of abstractions, architecture and flow of control
   - Target a different aspect of the codebase (eg. similar features, high level understanding, architectural understanding, user experience, etc)
   - Include a list of 5-10 key files to read

   **Example agent prompts**:
   - "Find features similar to [feature] and trace through their implementation comprehensively"
   - "Map the architecture and abstractions for [feature area], tracing through the code comprehensively"
   - "Analyze the current implementation of [existing feature/area], tracing through the code comprehensively"
   - "Identify UI patterns, testing approaches, or extension points relevant to [feature]"

2. Once the agents return, please read all files identified by agents to build deep understanding
3. Present comprehensive summary of findings and patterns discovered

---

## Phase 3: Clarifying Questions

**Goal**: Fill in gaps and resolve all ambiguities before designing

**CRITICAL**: This is one of the most important phases. DO NOT SKIP.

**Actions**:
1. Review the codebase findings and original feature request
2. Identify underspecified aspects: edge cases, error handling, integration points, scope boundaries, design preferences, backward compatibility, performance needs
3. **Put every question to the user**, in a clear, organized list unless they prefer another style
4. **Wait for answers before proceeding to architecture design**

If the user says "whatever you think is best", provide your recommendation and get explicit confirmation.

---

## Phase 4: Architecture Design

**Goal**: Design multiple implementation approaches with different trade-offs

**Actions**:
1. Launch 2-3 `mega-pack:code-architect` agents in parallel with different focuses: minimal changes (smallest change, maximum reuse), clean architecture (maintainability, elegant abstractions), or pragmatic balance (speed + quality)
2. Review all approaches and form your opinion on which fits best for this specific task (consider: small fix vs large feature, urgency, complexity, team context)
3. Present to user: brief summary of each approach, trade-offs comparison, **your recommendation with reasoning**, concrete implementation differences
4. **Ask user which approach they prefer**

---

## Phase 5: Implementation

**Goal**: Build the feature

**DO NOT START WITHOUT USER APPROVAL**

**Actions**:
1. Wait for explicit user approval
2. Note the current commit and any uncommitted changes, so Phase 6 can show only this feature's diff
3. Read all relevant files identified in previous phases
4. Implement following chosen architecture
5. Follow codebase conventions strictly
6. Write clean, well-documented code
7. Run the checks the project requires and fix what this change broke
8. Update todos as you progress

---

## Phase 6: Quality Review

**Goal**: Ensure code is simple, DRY, elegant, easy to read, and functionally correct

**Actions**:
1. Decide how the reviewers get the feature's changes. They have no Bash and can't run `git diff`:
   - **By default,** give them `base` (the commit noted in Phase 5) and `dir` (the full path of the repository or worktree folder). Tell them to call `review_diff` with those two arguments, and to read the feature's untracked files. Don't paste the diff
   - **If Phase 5 noted uncommitted changes, or `review_diff` isn't listed or fails,** collect the feature's diff yourself, from that commit, including new untracked files, and paste it
2. Launch 3 `mega-pack:code-reviewer` agents in parallel with different focuses: simplicity/DRY/elegance, bugs/functional correctness, project conventions/abstractions. Put the list of changed files in each prompt, with `base` and `dir` or the diff
3. Consolidate findings and identify highest severity issues that you recommend fixing
4. **Present findings to user and ask what they want to do** (fix now, fix later, or proceed as-is)
5. Address issues based on user decision, then rerun the project's required checks

---

## Phase 7: Summary

**Goal**: Document what was accomplished

**Actions**:
1. Mark all todos complete
2. Summarize:
   - What was built
   - Key decisions made
   - Files modified
   - Suggested next steps

---
