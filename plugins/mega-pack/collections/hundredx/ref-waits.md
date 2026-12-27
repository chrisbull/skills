<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Waiting and closed runs

## Waiting and closed runs

### Waiting for a judge or child

- A judge or child takes 10 to 60 minutes, and what you do meanwhile depends on the app.
- When the app wakes the thread: when the reply that started the helper says it will, do not sleep and do not poll. Do the work that does not need the result: commit, keep `STATE.md` true, run the next shots, write the next ask. Then end your turn, and the end of the helper starts the next one. Read the result once then. A watchdog tick that arrives meanwhile is answered as section "Watchdog: the scheduled tick" says.
- When the app does not wake it: wait inside the turn. Run `sleep 240` in the shell, check the findings file, and repeat. A tool call that waits on the result gives up after about a minute, so never use one.
- Either way the log holds the start and the task id, so a resumed thread knows one is running and never starts a second judge for the same loop.

### When the app asks again after the run is closed

- Cursor adds turns of its own after a run has finished, and a reply to each one is a new message in the chat. Two kinds, both measured on the owner's Mac in the Starkin chat, where 205 of the first kind came after the closed runs.
- "Your previous response was interrupted. Continue from where you left off." The agent host adds it when it retries a turn whose last message is already the agent's own, which is what a stream dropped before its end looks like. The replies it followed were whole in the transcript, so each one was answered with the same closing message again. The host's log for those hours holds `Stream ended without turnEnded`, `Premature close`, `NGHTTP2_INTERNAL_ERROR` and `socket_reset`, and at one point "Agent turn stopped after repeated resume attempts". Cloudflare WARP was installed on that Mac. Neither text is in 100x, so no setting of the skill or the tool makes it.
- "Briefly inform the user about the task result and perform any follow-up actions." A background job ends and wakes the thread. It came for jobs of earlier days as well.
- Answer them as section "Finish and close the run" says under "After the run is closed": one line each, and `100x finish --show` for the one resend.
- What may stop the first kind is the owner's to try: Cursor's HTTP Compatibility Mode (the setting `cursor.general.disableHttp2`), and Cloudflare WARP or a VPN off for a while. Unproven: nobody has reported that either one helped.
