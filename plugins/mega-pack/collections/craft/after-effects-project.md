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

Before you move or share a project, run File → Dependencies → Collect Files with Source Files set to All. Tick Reduce Project first to drop unused items. Consolidate All Footage and Remove Unused Footage slim the project further. Hand off the collected folder, never a bare `.aep`. Reduce Project is destructive to unused items, so save first.

### Script batches with ExtendScript

Run `.jsx` scripts from File → Scripts → Run Script File, or dock one as a panel from the ScriptUI Panels folder. Wrap every batch in `app.beginUndoGroup("name")` and `app.endUndoGroup()`, so one Undo reverts it. Apply effects by matchName (for example `"ADBE Gaussian Blur 2"`), not by display name, which changes between language versions. Scripts that save or render need Preferences → Scripting & Expressions → Allow Scripts to Write Files and Access Network.

```javascript
app.beginUndoGroup("My Batch Op");
var comp = app.project.activeItem;
if (comp && comp instanceof CompItem) {
  var sel = comp.selectedLayers;
  for (var i = 0; i < sel.length; i++) { /* operate on sel[i] */ }
}
app.endUndoGroup();
```

The original batch scripts (rename with an increment, sequential offset, and apply an effect to selected layers) are not carried into this collection. Write a small script with the pattern above when you need one of those jobs.

### Done when

The project follows the folder and name scheme, and it opens from its Collect Files folder with no missing footage or fonts.
