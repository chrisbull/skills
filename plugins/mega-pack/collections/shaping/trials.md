# Learning before building

## Answer one design question with a disposable prototype

Use when an argument on paper keeps going round. Write the question and what each answer would change before any code. If no answer would change the plan, skip the prototype. Use synthetic data, keep it away from real accounts and stores, and label it clearly as a trial. Pick the branch, logic or UI, from the question and the surrounding code; ask if the user is reachable. If the question is ambiguous and the user cannot be reached, default from the code (a backend module means logic, a page or component means UI) and state that assumption at the top. Put the prototype next to the module or page it prototypes, named so it reads as a prototype, and follow the project's routing convention for throwaway UI routes.

**Behavior: "do these rules hold up?"** Put the rules in one small unit with no screen or storage code: current state and action in, new state or refusal out. Add a thin page or command around it that shows the whole state after each action, in the words the business uses. Package it as one HTML file that opens on double-click, with a tab per scenario, so a non-developer can run it with no setup. Prepare a normal run, an awkward order of events and one action that must be refused, each starting from the same reset. Give it to the person who knows the work and watch for "that shouldn't be possible".

**Appearance: "which arrangement works?"** Follow the project's design rules and approvals. Show about three options (never more than five) that differ in structure, not only color or wording. Put them in the real surrounding page with the same realistic content, including long and empty cases, because an isolated page hides crowding. Make switching easy and each option linkable. Keep actions inert, and make sure the switcher cannot reach production. Apply the required post-edit pixel audit.

**Feasibility: "can this work at all?"** Test the riskiest step alone with a representative size. Record the environment and the measurement. One fast run on a laptop does not settle production load.

Keep every kind small:

- One command or one file to start, with no new framework for the trial.
- A time limit agreed up front. At the limit, report what is known instead of polishing.
- No persistence by default. Storage only when storage is the question: a scratch database or local file with a clear `PROTOTYPE, wipe me` name.
- Skip polish: no tests, no error handling beyond what keeps it runnable, no abstractions. Check that the trial really exercises the question. A bug in it can give a false answer.

Example: a library asks whether a hold can expire while the building is closed. Three buttons, "place hold", "close for the day" and "advance one day", expose the unclear case in minutes: the hold expires on a Sunday when nobody could collect it. The decision is to count open days. No screen design was needed.

**Finish with a record:** `question | what was tried | what was seen, by whom | decision and owner | still unknown | where the trial is kept`. "I want this part of A with that part of B" is a useful answer; confirm the combination, since nobody has seen it yet.

Rebuild the chosen behavior in the real code with normal tests, errors and review. The rules unit may move across after that review; the shell around it may not. Then remove the trial from the main line. Capture the trial on a throwaway branch kept out of main, and point to it from the decision record. A liked prototype is a preference, not approval to ship. Record the verdict and the question it settled in the issue or a commit.
