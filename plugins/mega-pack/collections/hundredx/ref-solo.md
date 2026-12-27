<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Solo run: challenge rules and files

## Solo challenges in files

**This is self-review, not another judge.** Pick the seat before reading the work. In the first code round, be the staff engineer who will be called when it breaks. In the second code round, be the tester looking for unexpected inputs. Count within that lens, not by total elapsed rounds.

**For a loop, use the loop number instead.** The original cycle was 1: a stranger on a phone, 2: a user on the slowest phone, 3: a skeptic who knows the best alternative, then repeat. A fill clock does not turn a code round into a polish loop. Never use the same seat for consecutive looks. Recheck from a different seat than the first, and record the actual perspective in `Seat:`.

### The honest limit

Changing seats does not remove the builder’s blind spots. Tell the owner: “I checked my own work. No second model reviewed it.” If an independent check is required, leave it outstanding. `hundredx:100x-judge` describes a separate review; looking it up does not authorize or start one.

### Where each look falls

- Stage 0: the plan challenge, before building.
- Core, build and depth: one challenge each, at the end of that stage.
- Stage 5: the red run, then the properties challenge when the ledger has rows.
- Each pass or fill round: a loop challenge. The Skeptic lens and the final stretch are round challenges.
- Stages 7 and 8: inspect all owed challenges and results before closing the journal. Native finish cannot verify these files.

### The question

Start every challenge with these words, asked of the work as if someone else had made it:

> Let's analyze this. Is it correct? Is it good? Be brutal. Assume it is not, and find out why.

### The rules of a challenge

1. **Freeze the revision.** Commit only authorized changes. The judged state must not move while you judge it. Stop only your own temporary server if a round needs its port.
2. **Change chairs.** The `Seat: <who>` line goes under a challenge file's title and on line one of a round's `findings.md`. Until the findings are written, you are a stranger who owes this build nothing and knows none of its reasons.
3. **Read what a stranger reads:** the brief, ask file, running product, screenshots and ledger, not `STATE.md`, decision rows, commit messages or earlier answers. For a screen, write one line per screenshot of what you see in ten seconds, before reading what changed.
4. **Suspect first, then test.** Before running anything, write each suspicion as a sentence that could be false, such as "a second tap while the total loads charges twice". Then run something for each.
5. **Proof from this look.** Each suspicion ends with `Proof:` and `Result: holds` or `Result: broken`. Proof is a backticked command with its output, an opened screenshot, a file path, or a commit. "It looks fine" is not proof, nor is a bare number or words with a slash: put the number beside the command that printed it, and check it a second way in a script sharing no code with the project. Number suspicions `S1`, `S2` and recheck items `R1`. A finding line starts with `blocker`, `major`, `minor` or `nit` (or `F1 [major]`) and ends the suspicion list above it.
6. **Findings before fixes.** Write the whole file with severities, then triage, then fix. A fix made while judging is a finding nobody saw.
7. **Answer as the opponent.** To reject a finding, write the best case that it is right, then the command or screenshot that beats it. Reread the rejections when you reject more than a third.
8. **A clean look is suspect.** Write what each probe would show if the work were broken, then look again from another seat with harder inputs. A clean result stands only when the recheck is clean too.
9. **Yes is the hardest word.** Before writing "Ready to ship: yes", finish "I would not ship this because...". If that finishes with something that reproduces, the answer is no.
10. **Judge the hardest way.** Judge the work the way that is hardest on it.

### Seats

Write the chosen seat in the brief and the challenge record. A lens chooses by position within its pair; a loop takes its chair by its number.

- **plan:** the owner reading `project.md` cold on day two, who wanted something else.
- **core:** the owner opening the slice cold, with a minute.
- **build:** a stranger on a fresh clone who owes the builder nothing.
- **depth:** the owner who wanted no extra features and will notice each one.
- **properties:** an adversary holding the spec, paid per counterexample.
- **Code round:** a staff engineer paged when it breaks; second code round, a tester paid per bug.
- **UI and UX round:** a stranger on a phone with ten seconds; second, a first-time user on the slowest phone.
- **Ship round:** someone deciding whether to put their name on it, who knows the best alternative, or a competitor seeking a reason not to pick it.
- **Polish pass or fill round:** one of three chairs by number: a stranger on a phone, a user on the slowest phone, or a skeptic who knows the best alternative.

### Plan, core, build, depth and properties: challenge files

Create a fresh private challenge file for each required look; never overwrite an existing one. Name the seat, source material, questions and suspicion format. Reconcile these files against the stages above and logged skips. No native helper creates or certifies them.

```text
    # Challenge: build
    Seat: a stranger on a fresh clone

    ## Suspicions
    - S1 <possible failure>. Proof: <opened file or executed check and observation>. Result: <holds or broken>
    (at least five in all, each with its own ID)

    ## Fixes
    - S1 <commit, path or command for the correction>; <what you reran and observed>

    Verdict: <leave open until checked>
```

A screenshot counts only after you open and inspect it. An unopened image cannot support `holds`. Record at least five suspicions, each with an ID, proof naming a command, file or commit, and an observed result.

- **Nothing broke:** write `## Recheck` with its own different `Seat:` line and at least three harder suspicions in the same form. Only two clean looks permit `Verdict: holds`.
- **Any break, including one first found on recheck:** the closing verdict changes to `fixed`, never `holds`. First put one item under `## Fixes` for every break, starting with the suspicion’s ID and naming a commit, path or command. State what you reran and what happened. If a fix is untested or still fails, leave the challenge open rather than claiming `fixed`.

### The property attack

Attack each registered promise on the real implementation. For conservation, order, idempotence, bounds and authorization, add each applicable unstated obligation via `run.py rule` or document an approved excluded proposal via `run.py waive`. Do not waive existing rules. Widen bounds, label small-size-only results `bounded` and name gaps. For each touched property repeat the failing control and real check, inspect mutation survivors and compare fresh results with `run.py recover`. Follow `hundredx:100x-ref-solo-challenges` for the loop, round and property procedures.

### Loop and round challenges

- Follow the loop and round procedures in `hundredx:100x-ref-solo-challenges`. Start a loop from `ask.md`, record at least five suspicions and run the flow with your own inputs. Write `judge.md` and a clean-look recheck where needed before `answers.md`. Start the next pass with a correction for drift or a worse result. If you cannot see the images, record a blocker, `Better: no` and no visual review.
- For stage 6 use the requested round count. One or two rounds each test the whole product. Otherwise move from code and behavior to UI and UX, then ship. Include prior findings and answers but not builder preferences or decisions. Before testing, write at least eight suspicions. Include problems discovered along the way. Every broken suspicion needs a severity-tagged finding and an evidence-backed decision. Preserve the original findings, fix blockers first and recheck every accepted fix.
- Repeat the property attack in code and ship rounds whenever the ledger has rows. Use a round challenge for the Skeptic lens and final stretch of a fill clock. Replace any helper, backup or fallback step with your own written challenge.

### Trust and recovery

No other model, background child or external judge. Grind requires a fresh judge and cannot run solo. Never change mode or set a late clock to excuse missing evidence. Keep the actual state and private challenge files current. After interruption, inspect `run.py recover`, `run.py report` and those files before continuing. Missing evidence is a gap, not a pass. Only shorten through an owner-authorized scope change or wrap-up.

Record the actual builder identity if known. Label the report and final message as self-review: the builder judged the work and no other model looked. If an authorized gallery exists, use the solo warning, never an independent clearance.
