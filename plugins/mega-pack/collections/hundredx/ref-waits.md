<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Waiting and closed runs

## Waiting and closed runs

**Resume the recorded job, never start a second judge for the same loop.** Read the existing journal with `python3 -IB "$HX/run.py" recover` from the approved job directory (`HX` is the physical `toolkit/hundredx` directory). Match `pending_reviews` to the host task ID, loop, revision, start and deadline. If the journal is missing or ambiguous, reconcile the host history first. Silence and a timeout are not completion.

**Never hold a tool call open waiting for the judge.** The short-lived calls this procedure was written for give up after about a minute. Choose the wait method from the host’s actual notification behaviour, not the expected duration.

### Waiting for a judge or child

The original guide allowed 10–60 minutes for a review. Use the actual job deadline. On a new authorized dispatch, log the real start and task ID immediately: `run.py review-start ROUND HOST COMMIT START_UNIX END_UNIX` in the existing journal. `HOST` is the task handle, not the app name. For overnight children use `night.py history SLUG` to reconcile the existing child. Neither tool starts a job.

- **Completion wakes this chat:** do not sleep or poll. Finish only unrelated, authorized work that cannot move the reviewed revision. Yield the turn. On the matching notification read the result once, checking the task ID and revision.
- **No completion notice:** where a separate bounded shell wait is permitted, use `sleep 240` in that shell, check this job’s findings file and repeat until completion or the deadline. Shorten the final interval to the time remaining. Do not run that loop inside a tool call. On a host that forbids polling, use its supported completion wait or arrange a resume against the same ID. If neither is available, report the pending job, not a second launch.
- **At the deadline:** verify host state and inspect the actual findings. A partial file may still be growing. Only after verified completion or cancellation record `run.py review-end ROUND HOST complete|partial|unreviewed NOTE` with the same IDs. Empty findings are unreviewed, not clean. If you cannot establish that it ended, keep the pending record and tell the owner what is unknown.

### When the app asks again after the run is closed

**A host retry is not a new owner request.** Check the recorded closure and delivery first. Answer each routine closed-run prompt in one line. Never repeat the finish, restart work or infer approval.

- “Your previous response was interrupted. Continue from where you left off.” The host may retry a turn whose last message is already the agent’s own, for example after a dropped stream. Neither this prompt nor the host log text comes from the skill or controller. No build setting creates or suppresses it.
- “Briefly inform the user about the task result and perform any follow-up actions.” An older background job may have just ended. Match its ID. If already delivered, a sufficient acknowledgment is “That job already finished; the result is above.” Use this only when verified.

**One resend at most.** For uncertain interrupted delivery, recover the exact safe closing message. The historical `100x finish --show` read it without closing again. Locally `python3 -IB "$HX/100x.py" finish --show` prints the `finish_summary` from `run.py recover`, not necessarily the original message. Compare the transcript or saved report, check privacy, resend the original once if needed and note the delivery. If only a summary survives, label it as such. See `hundredx:100x-ref-finish`.

The old Cursor notes suggested the owner could try HTTP Compatibility Mode (`cursor.general.disableHttp2`) or temporarily turn off Cloudflare WARP or a VPN. Nobody reported that either helped. These are unverified troubleshooting ideas, not a diagnosis or permission to alter security, network or editor settings.
