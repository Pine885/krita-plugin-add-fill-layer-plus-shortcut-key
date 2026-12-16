# Animation Frame Actions

Krita actions for animation keyframes: duplicate a keyframe, clone a keyframe, create a blank or hold frame, remove frames, mirror keyframes, and turn a static paint layer into an animated one. Includes settings for clip-end behavior. Works with Krita 5.3+ and Krita 6.0+.

## Install

1. Download `animation_frame_actions.zip`.
2. In Krita, go to **Tools > Scripts > Import Python Plugin from File...** and pick the zip.
3. Restart Krita, then enable **Animation Frame Actions** in **Settings > Configure Krita > Python Plugin Manager** if needed.

Find all actions under **Tools > Scripts** (no default shortcuts). Assign shortcuts in **Settings > Configure Krita > Keyboard Shortcuts**.

## Actions

Move the playhead to the keyframe, hold frame, or blank frame you want to edit before running an action.

- **Create Duplicate Frame**: Copies the current keyframe to the next frame and moves the playhead there. If the next frame already has a keyframe, later keyframes shift right. On a hold frame, turns the hold into a real keyframe without moving the playhead.
- **Create Linked Duplicate Frame**: Same as **Create Duplicate Frame**, but the copy is a cloned keyframe that stays linked to the source drawing.
- **Create Blank Frame**: On a keyframe, inserts a blank keyframe after it and moves the playhead onto the new frame. On a hold frame, makes a blank keyframe at the current frame. Extends the clip range by one frame at the clip end.
- **Insert Hold Frame**: Inserts a hold frame after the current keyframe and moves the playhead onto it, extending the clip range by one frame at the clip end.
- **Remove Frame**: Removes the keyframe so the previous keyframe holds through it. On a hold frame, removes that frame and pulls later keyframes left; with **Clip End: -1** on, the document clip range also shortens by one frame. On the clip's first keyframe, the first press removes the keyframe and leaves a blank first frame, and a second press on that blank frame pulls later keyframes left and, with **Clip End: -1** on, shortens the clip range by one frame. On the last frame, shortens the clip range by one frame when **Clip End: -1** is on. Does nothing before the first frame when no later keyframe exists. If the frame is a cloned keyframe, Remove Frame only makes it unique; press it again to remove the now-unique keyframe, and again to pull the resulting hold.
- **Move Frame Forward / Move Frame Backward**: Mirrors the current keyframe one frame in that direction and keeps the moved keyframe active. Requires a keyframe on the current frame, except that a hold frame on the last frame can move forward across the clip end when **Loop move at clip ends** is on. When the destination already has a keyframe, the two keyframes swap. When the destination is a hold frame or a blank frame, the keyframe moves there and the source frame shows the moved drawing as a hold; before the first keyframe of the layer, the source is left blank. With **Loop move at clip ends**, **Move Frame Forward** on the last frame wraps to the first frame and **Move Frame Backward** on the first frame wraps to the last frame; with it off, moves stop at the clip edges. A wrap that involves a hold frame on the other edge turns that hold into a real keyframe first, so both edge frames end up with real keyframes: the first shows the old last drawing and the last shows the moved keyframe.
- **Frame Action Settings**: Opens the settings dialog.

## Settings

Found under **Tools > Scripts > Frame Action Settings** (saved to `<AppDataLocation>/animation_frame_actions/config.json`):

- **Clip End: -1** (off by default): Shortens the document clip range by one frame when **Remove Frame** pulls later keyframes left (on a hold frame or the first keyframe of the clip) or removes a hold frame on the last frame. Other layers are not shifted, so their last keyframe can fall outside the clip range. When off, the clip length stays unchanged (removing a hold frame on the last frame does nothing). Move actions never change the clip length.
- **Loop to start at copy/duplicate** (off by default): Lets **Create Duplicate Frame** on the last frame wrap to the clip's first frame and overwrite what is there instead of extending the clip range.
- **Loop move at clip ends** (on by default): Lets **Move Frame Forward** on the last frame wrap to the first frame and **Move Frame Backward** on the first frame wrap to the last frame. The two keyframes swap when both frames have one. Moving onto a hold frame or a blank frame normally leaves the source as a hold of the moved drawing; at the first frame the source is left blank. A wrapped move involving a hold frame is the exception: the hold becomes a real keyframe first and the two keyframes swap, so the first frame keeps the old last drawing and the last frame keeps the moved keyframe as a real keyframe. When off, edge moves do nothing.

## Notes

- Works on paint layers. Select a single frame column on one layer. Actions do nothing while more than one frame is selected on the timeline, or while multiple layers are selected.
- On a static paint layer with no animation, **Create Duplicate Frame**, **Create Linked Duplicate Frame**, **Create Blank Frame**, and **Insert Hold Frame** first turn the layer into an animated one at the current frame and keep its drawing: the original drawing becomes the first keyframe, and a later frame gets a copy. The layer must be visible and unlocked. This conversion is one-way: undoing the added keyframe or deleting all keyframes does not turn the layer back into a static one. Duplicate the layer, or reopen an earlier version of the document, if you need a plain static layer again.
- Duplicating or cloning replaces whatever is currently on your system clipboard.
- Krita's timeline frame clipboard references the source layer and frame column, not a pixel snapshot. Moving the copied keyframe away from that column before pasting can make the paste do nothing or copy the new column contents; native Krita **Copy Keyframes** / **Paste Keyframes** behaves the same. The move actions do not touch the clipboard.
- Deleting a cloned keyframe is a step, not one-shot: the first Remove Frame makes it unique, the next removes the keyframe, and a further press pulls the hold. Make Unique is a separate **Make clones Unique** undo step.
- Edits support `Ctrl+Z` undo, including clip-range changes when shortening or extending the clip range.
- **Known Krita bug:** changing the clip range can add a redundant **Update Animation Settings** entry to the undo history. The entry has no visible effect, and stepping through it in the Undo History docker can crash Krita. This plugin suppresses those entries for its own actions. Scripts, other plugins, and manual frame-rate/clip-range edits in the timeline title bar are still affected. If you hit this, undo with `Ctrl+Z` instead of the Undo History docker until Krita fixes it.
