<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Keep an After Effects project portable

## Organize, relink, hand off and script an After Effects project

**Choose the action first.** For a moved asset use Replace Footage; for handoff use Collect Files. For a batch, inspect the JSX and selection before running it. Check what the script writes:

- **Selection only:** the blur needs no file or network permission. Test on a disposable duplicate comp: select 12 eligible layers, run the batch and verify one Undo removes all 12 new effects. Discard the test comp. Reselect the intended layers in the original, apply once and verify all 12 effects are present. Undo does not reverse file writes.
- **Scripted save or render:** trace each write, including logs, sidecars and temporary files. A JSX that saves its own file (`File.open` in write or append mode) needs Preferences → Scripting & Expressions → **Allow Scripts to Write Files and Access Network** enabled. That's a combined grant, not a per-file exception. If off, stop before editing, omit optional writes or use a native save. Never switch it on automatically. Only the operator should authorize a reviewed writer and restore the prior setting afterward. File approval isn't network consent.
- **Native save or Render Queue:** adding a queue item is not itself a script file write. Don't prescribe broader scripting access just because a workflow ends in a save or render. Check the host operation on that AE version, OS access, free space and a fresh destination. For example, a queue render and a JSX-written CSV have different access paths: verify the movie and the report separately. If either fails, inspect which operation failed before rerunning.

### Preflight a JSX that writes a file

A script saving a report beside a render needs **Allow Scripts to Write Files and Access Network** on for the report. The 12-layer blur below doesn't. Put this guard **before** the first mutation of a writer, not in a selection-only tool. It reads the current preference once and stops on off, missing or unexpected values. This internal key may vary by build; on failure inspect Scripting & Expressions in the UI rather than guessing or setting it from code.

```jsx
(function () {
  var flag;
  try {
    flag = app.preferences.getPrefAsLong("Main Pref Section", "Pref_SCRIPTING_FILE_NETWORK_SECURITY");
  } catch (err) {
    throw Error("Cannot verify script write permission; check the setting manually");
  }
  if (flag !== 1) throw Error("Script write permission not confirmed; no changes made");
})();
```

**Operator check:** run only the guard first. An error means stop; no error means the flag read as enabled, not that an output succeeded. Never test by opening an existing file for writing: that can truncate it. For an authorized export, confirm a new destination, then check that the output reopens and the intended rows or frames are present. If the operator won't enable the combined grant, keep the batch selection-only and save natively instead.

### Folders

Use numbered bins so the sort order holds: `01_Comps`, `02_Precomps`, `03_Footage`, `04_Images`, `05_Audio`, `06_Solids` (leave AE's automatic Solids folder there), `07_Assets_3D`, `08_Reference` and `99_Old` for deprecated items you keep until final. Mirror these bins on disk so Collect Files stays clean. Drag each item into its bin straight after import.

### Names and labels

- Comps: `PROJECT_section_descriptor_v01`, with zero-padded versions. Shot comps may add a shot part: `PROJECT_section_shot_v02`.
- Precomps: `PRE_descriptor`. Controls: `CTRL_role`. Backgrounds: `BG_role`. Mattes: `MATTE_role`. Adjustments: `ADJ_role`.
- Rename every solid and null to its role. Never ship "Black Solid 12".
- No spaces or special characters in names destined for render farms or other operating systems. Keep names short but unique.
- Use one label-colour system, for example red for controls, blue for footage, green for precomps, yellow for text, purple for adjustments, orange for audio and grey for disabled or old items. Set labels with right-click → Label, customise them in Preferences → Labels, and select a whole group with Edit → Label → Select Label Group.

### Pre-comp discipline

- Pre-compose to group layers or to apply one effect to a group. Do not do it reflexively.
- When pre-composing one layer, choose "Leave all attributes in" to keep transforms on the outer layer, or "Move all attributes" to push them inside. The wrong choice shifts or rescales the result.
- Name and file each precomp immediately. Never leave "Pre-comp 1".
- Trim each precomp to its content, and keep nesting to two or three levels.

### Relink missing footage

AE references footage by file path, so a moved file shows as missing.

1. Relink one to fix many. Double-click the missing item, or right-click → Replace Footage → File, and point it at the moved file. Accept AE's offer to relink the other missing files from the same folder.
2. List what remains with File → Dependencies → Find Missing Footage (also Find Missing Fonts and Find Missing Effects).
3. Swap an asset with Replace Footage → File. It keeps every instance, effect, mask and keyframe. Deleting and re-importing does not.

### Hand off with Collect Files

Run File → Dependencies → Collect Files with Source Files set to All into a fresh private folder **after checking which assets may travel**. For a limited handoff choose only the intended comps and their dependencies. Generate the report; inventory fonts, plugins, external files referenced from expressions, proxies and linked projects separately. Never assume licenses or dependencies travel with the project. Open the collected `.aep` without access to the original paths, run the missing-item checks again and compare a representative render. Hand off the entire collected folder, not just the project file.

Do not reduce the working project. Only if a slim delivery is requested, work on the delivery project: Consolidate All Footage merges duplicate imports, Remove Unused Footage drops unused sources and Reduce Project keeps selected comps and dependencies. Check alternate cuts and expressions that look up items by name before removing anything. Reopen and test the slim version too.

### Script batches with ExtendScript

Read the kit guide `runtime/media.md` first. `$media` is the absolute kit root, **not** a folder beside incoming footage. Inspect the chosen `.jsx`, confirm the active comp and selection, then use File → Scripts → Run Script File on that reviewed file. These are one-shot commands, not dockable panels. Test on a small editable selection first. Customize a working script, never the installed plugin.

| File | Controls and acceptance check |
|---|---|
| `$media/after-effects/scripts/batch-rename.jsx` | Set `BASE_NAME`, `START_INDEX` and `PAD`. Check for collisions and expression references before renaming. Three selected layers with base `Tile`, start 8 and width 2 should become `Tile_08` through `Tile_10`. |
| `$media/after-effects/scripts/sequential-offset.jsx` | Select at least two layers. Set `OFFSET_FRAMES`; `ORDER_BY_SELECTION` false sorts by current start time. Check actual returned order if true. At 25 fps an offset of 3 makes starts at 1, 1.12 and 1.24 s from a base of 1 s. This moves layer start times, not necessarily trimmed visible in-points. |
| `$media/after-effects/scripts/apply-effect-to-layers.jsx` | Set `EFFECT_MATCHNAME` to a stable internal ID such as `ADBE Gaussian Blur 2`, not localized display text. Verify the effect stack and parameters; adding a default blur need not visibly change pixels. Ineligible layers are skipped. Don't run twice blindly. |

**Custom effect batch:** put both blocks in one reviewed `.jsx`. Select the intended layers in the active comp, not items in the Project panel. This example adds a new Gaussian Blur to each eligible layer and sets Blurriness to 12, rather than leaving a zero-strength effect. It uses internal match names for both the effect and control, not translated labels. It doesn't save files, queue a render or use the network.

```js
function applySelected(comp, matchName) {
  if (!(comp instanceof CompItem)) return;
  var layers = comp.selectedLayers;
  if (!layers.length) return;
  app.beginUndoGroup("Apply selected effect");
  try {
    for (var i = 0; i < layers.length; i++) {
      if (layers[i].locked) continue;
      var stack = layers[i].property("ADBE Effect Parade");
      if (!stack || !stack.canAddProperty(matchName)) continue;
      var effect = stack.addProperty(matchName);
      if (matchName === "ADBE Gaussian Blur 2") {
        var amount = effect.property("ADBE Gaussian Blur 2-0001");
        if (!amount) throw new Error("Check the Blurriness control in this AE build");
        amount.setValue(12);
      }
    }
  } finally { app.endUndoGroup(); }
}
```

```jsx
applySelected(app.project && app.project.activeItem, "ADBE Gaussian Blur 2");
```

Count **new** instances and inspect Blurriness on each one. Locked layers and layers without a compatible Effects group are skipped. If fewer than 12 qualify, report the shortfall, not 12 successes. One Undo reverts a partial batch; `finally` closes the group but does not roll back errors. Undo the partial run before retrying or it will stack more effects. For labels instead, replace the entire stack lookup, insertion and parameter edit with `layers[i].label = 2;`.

### Done when

For handoff, open the collected package without the original media paths and check footage, fonts and layer names. For a batch, confirm the single Undo restored the test comp. In the original comp, verify the requested edits remain on every eligible layer and excluded layers stayed untouched.
