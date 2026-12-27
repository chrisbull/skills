<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Keep an After Effects project portable

## Organize, relink, hand off and script an After Effects project

Never hand off default layer or composition names such as `Black Solid 1` or `Pre-comp 1`. Run one final list check after collecting the project and before delivery.

Keep the project organized, portable and automatable. Organization matters most before the first import.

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

**Check which operation writes.** These three selection-only scripts need no external access. A reviewed JSX that writes a sidecar through `File.open` (e.g. `report.open("w")` on a new File object) requires the host's **Allow Scripts to Write Files and Access Network** permission (Scripting & Expressions preferences). That broad switch is not permission to send data. If disabled, stop before writing; do not change it automatically. For a native project save or Render Queue output, check the actual destination, OS write access, available space and collisions separately. Queuing a render is not itself a direct script file write. If a render script also writes a log or creates files directly, check the scripting permission for that step too. Verify both the rendered file and any required sidecar; success in one does not prove the other.

For a custom batch, guard `app.project.activeItem instanceof CompItem` and a nonempty selection before starting. Iterate the captured selection, not every layer. Close the undo group in `finally` even when an intermediate layer fails. A group enables one Undo; it doesn't roll back a partial operation by itself.

```javascript
(function () {
  var comp = app.project && app.project.activeItem;
  if (!(comp instanceof CompItem)) return;
  var layers = comp.selectedLayers;
  if (!layers.length) return;
  app.beginUndoGroup("Label selected review layers");
  try {
    for (var i = 0; i < layers.length; i++) {
      if (!layers[i].locked) layers[i].label = 2;
    }
  } finally { app.endUndoGroup(); }
}());
```

### Done when

The project follows the folder and name scheme, and it opens from its Collect Files folder with no missing footage or fonts.
