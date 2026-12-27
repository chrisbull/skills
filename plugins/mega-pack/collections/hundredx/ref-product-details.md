<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Finished product details

## Finished product details

**Prove another person can start it.** Verify the README from a fresh checkout with the declared toolchain, frozen dependency install, required services, production build and production start. Follow the owner’s first path there. Include a settings example using names and dummy values only, where to configure each required setting, how to restart, the URL and what success looks like. Check code, logs, served bundles, source maps and downloads for unintended disclosure without printing secrets. Server credentials stay server-side. If setup is missing, put the owner’s exact steps first and label the stand-in; never call a key-dependent live path working based on a fake.

### How the list is used

- The `100x-cook` skill turns one sentence into a product, and this list is how it knows what "finished" means. A prototype works when you show it. A product works when a stranger uses it and nobody is there to help.
- Go through it once in Stage 0, while you write the prompt. Every line that fits becomes an ask in `.100x/project.md`, with how to check it. A line that does not fit gets one line under Assumptions with the reason ("no accounts: everything stays on this device"). Skip none silently.
- Then stop: what is not on this list and not in the brief is a next ask, not a feature.

### The job, the first minute and failure

- The second visit is as good as the first: what they were doing is easy to find.
- It says what it is and what to do first, with no tour.
- No dead ends: every button does something, every link goes somewhere, no "coming soon".
- Doing something twice, going back, two tabs open: no doubles and no broken state.

### People and their data

- Nobody can read or change what belongs to someone else. Test it with two accounts, by address and by request, not by looking at the screen.
- It says what it keeps, in one short page when it keeps anything about people.

### Where it runs

- The phones and screens the brief means, or a phone and a laptop when it names none.
- With a keyboard only, with text made larger, and with colours a person can read.
- Quick enough that nobody wonders whether it is working.

### Ready to hand over

- Leave automated tests covering the one main job from start to end so the owner can change it safely. For payments, take a synthetic order through confirmation, reload and check the amount and a single recorded payment. Repeat with a declined payment and retry. Give the owner the exact test command, expected outcome and fixture limitations in the README. A passing stand-in test does not verify the live gateway.

### Paid services and keys

- Never sign up, buy or use a key that is not this project's own. Build the real connection, run it in the service’s test mode when authorized and configured with the project’s test key, and otherwise against a stand-in that says it is one.
- The final message puts it first: "Payments need your Stripe key, three steps in the README".
