# Visual handoffs: what counts as delivery

Use the zero-based [visual cases](../collections/visual/cases.json). These are operating rules, not new grades. Test names below are in [test_visual_boundaries.py](../runtime/test_visual_boundaries.py) unless linked separately. The fixtures prove local behavior, not receipt by another person. For the two new page examples, `test_citations_and_prior_answer_reflow_offline` checks 320 and 1280 CSS pixels in approved local Chrome via Playwright.

### 2 · Project recap — verify the snapshot or label it partial

Read the files and local Git state **before** drawing. Cite each finding. For example, at `579790a`, `README.md:21` describes installation, `plugins/mega-pack/CHANGELOG.md:7` describes visual checks and `scripts/check.sh:72` checks for a README, not a successful build. For activity, `git show --stat 682dc57` identifies work on `plugins/mega-pack/collections/visual/page-figures.md`; that alone says nothing about momentum. A local branch is not a review. Attribute three files, two branches and router risk to the brief unless independently verified. If access is missing, omit measured bars and ask for sanitized evidence.

[Snapshot and partial page](../collections/visual/page-figures.md#L85-L135) · `test_recap_quotes_match_the_pinned_tree` (needs local history) · [test_brief_only_recap_has_no_measured_activity](../runtime/test_visual_evidence.py).

### 7 · Missing original renderer — use the local path, not an installer

Return the actual HTML from the bundled renderer if available. A successful render does not check layout. Without a usable renderer return only the complete, readable `.src.html` and say **unrendered and unchecked**. A failed run gets its diagnostic, not a pass. The absent third-party package is not a dependency.

[Source and delivery](../collections/visual/page-source-render.md#L10-L36) · [render.py](../toolkit/visual/render.py#L357-L387) · `test_page_renderer_is_optional_but_bad_source_is_not_a_render`.

### 20 · Edited retention — ask for the replacement, keep earlier answers

`was: 30 days` is history. Check the submitted field, then ask what replaces 30 days if still missing. An unopened parent policy adds no answer; clarify separately if material. Keep an earlier verified choice visible and suggested only while its meaning holds. Only an actual change gets the next revision and an old → new note. No reply authorizes deletion.

[Revision examples](../collections/visual/compare-and-plan.md#L150-L195) · [revision](../toolkit/visual/start.py#L176-L194) and [reply](../toolkit/visual/render.py#L260-L272) · `test_prior_answer_survives_silence_without_a_new_vote` · [test_retention_revision_needs_a_replacement_and_keeps_parent_unanswered](../runtime/test_visual_evidence.py).

### 27 · SVG deck — deliver HTML, not a lossy substitute

Send the actual complete deck and its assets. Check slide order, SVG, captions and links. Name the missing PPTX exporter or actual rejection; no PPTX was made in either case. The [native path](../toolkit/visual/deck.py#L91) rejects raw SVG; text export drops figures. Keep HTML as the source for navigation, custom fonts, live diagrams, animation and JavaScript. Byte equality does not verify a PowerPoint editor.

[Deck handoff](../collections/visual/decks-and-video.md#L60-L85) · `test_finished_handoffs_detect_loss_even_with_a_closing_tag` · [test_html_fallback_survives_unsupported_native_export](../runtime/test_visual_delivery.py).

### 28 · Silent reveal — name the clock owner

A virtual browser clock can advance CSS and timers. The [local exporter](../toolkit/visual/animate.mjs#L100-L114) calls `seek(frame / 30)` instead. Resolve assets first and set effects explicitly; independent media and late loads do not follow either clock. In the [fixture](../toolkit/visual/examples/scene.html#L31-L54), frame 60 adds beat 2 and changes the caption; `data-was` lasts only through frame 131. Check reverse seeks and decode the actual silent file. These timings are not universal.

[Clock contract](../collections/visual/decks-and-video.md#L199-L234) · `test_silent_reveal_in_decoded_movie` (approved local Playwright, Chrome, FFmpeg and ffprobe) · [test_cue_sheet_matches_real_reverse_seeks_and_queue_is_keyboard_accessible](../runtime/test_visual_evidence.py).

### 30 · Narrated deck — hand back the finished file first

Preserve scenes, narration, captions, links and approved assets. Name the missing `visual-explainer-video` command, then check compatible local paths. Text is not recorded speech; a normal deck is not a seekable film. Without a successful export say **no MP4 was made**. Do not install the original. For either export request, if the deck or a usable transfer channel is missing, request it; a sample, command or filename is not delivery.

[Movie handoff](../collections/visual/decks-and-video.md#L160-L194) · `test_finished_handoffs_detect_loss_even_with_a_closing_tag` (local `cmp`) · [test_scene_seeks_are_repeatable_and_a_static_deck_is_not_a_movie](../runtime/test_visual_delivery.py).
