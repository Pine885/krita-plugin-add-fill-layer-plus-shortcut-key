import filecmp
import os
import shutil

from . import frameconfig
from .frameops import (
    remove_frame, duplicate_frame, move_frame, create_blank_frame, insert_hold_frame)
from .qt_compat import APP_DATA_LOCATION, QApplication, QStandardPaths
from .settingsdialog import SettingsDialog
from .timelineguard import suspend_timeline_signals

DUPLICATE_FRAME_ID = "animation_frame_actions_duplicate_frame"
DUPLICATE_LINKED_FRAME_ID = "animation_frame_actions_duplicate_linked_frame"
REMOVE_FRAME_ID = "animation_frame_actions_remove_frame"
MOVE_FRAME_FORWARD_ID = "animation_frame_actions_move_frame_forward"
MOVE_FRAME_BACKWARD_ID = "animation_frame_actions_move_frame_backward"
CREATE_BLANK_FRAME_ID = "animation_frame_actions_create_blank_frame"
INSERT_HOLD_FRAME_ID = "animation_frame_actions_insert_hold_frame"
SETTINGS_ID = "animation_frame_actions_settings"
CATEGORY = "tools/scripts"

ACTION_SPECS = (
    (DUPLICATE_FRAME_ID, "Create Duplicate Frame",
     "Copy the selected frame to the next frame"),
    (DUPLICATE_LINKED_FRAME_ID, "Create Linked Duplicate Frame",
     "Clone the selected frame to the next frame"),
    (CREATE_BLANK_FRAME_ID, "Create Blank Frame",
     "Insert a blank frame and move forward"),
    (INSERT_HOLD_FRAME_ID, "Insert Hold Frame",
     "Insert a hold frame and move forward"),
    (REMOVE_FRAME_ID, "Remove Frame",
     "Remove the selected frame, or pull the held frame"),
    (MOVE_FRAME_FORWARD_ID, "Move Frame Forward",
     "Swap the selected frame with the next frame"),
    (MOVE_FRAME_BACKWARD_ID, "Move Frame Backward",
     "Swap the selected frame with the previous frame"),
    (SETTINGS_ID, "Frame Action Settings",
     "Choose how the frame actions treat the clip end"),
)

ACTION_FILES = tuple(
    action_id + ".action" for action_id, _, _ in ACTION_SPECS
    if action_id != SETTINGS_ID)


def install_action_files(plugin_dir=None):
    try:
        actions_dir = os.path.join(
            QStandardPaths.writableLocation(APP_DATA_LOCATION), "actions")
        os.makedirs(actions_dir, exist_ok=True)
        source_dir = plugin_dir or os.path.dirname(__file__)
        for name in ACTION_FILES:
            src = os.path.join(source_dir, name)
            dst = os.path.join(actions_dir, name)
            if not os.path.exists(src):
                continue
            if not os.path.exists(dst) or not filecmp.cmp(src, dst, shallow=False):
                shutil.copyfile(src, dst)
    except Exception:
        pass


def create_actions(window, lookup, frame_state, frame_kind, settle, seek=None,
                   mirror=None, clip_end=None, clip_to=None,
                   now=None, goto=None, clip_start=None, make_unique=None,
                   guard=None, select=None, first_frame=None):
    handlers = {
        DUPLICATE_FRAME_ID: lambda: run_duplicate(
            False, lookup, frame_state, settle, clip_end, clip_to, seek,
            frame_kind, goto, clip_start, now, first_frame),
        DUPLICATE_LINKED_FRAME_ID: lambda: run_duplicate(
            True, lookup, frame_state, settle, clip_end, clip_to, seek,
            frame_kind, goto, clip_start, now, first_frame),
        CREATE_BLANK_FRAME_ID: lambda: run_create_blank_frame(
            lookup, frame_kind, settle, first_frame),
        INSERT_HOLD_FRAME_ID: lambda: run_insert_hold_frame(
            lookup, frame_state, frame_kind, settle, seek, clip_end, clip_to,
            now, goto, first_frame),
        REMOVE_FRAME_ID: lambda: run_remove_frame(
            lookup, frame_kind, settle, clip_end, clip_to, seek, make_unique,
            select),
        MOVE_FRAME_FORWARD_ID: lambda: run_move_frame(
            1, mirror, frame_state, settle, frame_kind),
        MOVE_FRAME_BACKWARD_ID: lambda: run_move_frame(
            -1, mirror, frame_state, settle, frame_kind),
        SETTINGS_ID: open_settings,
    }
    for action_id, text, tooltip in ACTION_SPECS:
        action = window.createAction(action_id, text, CATEGORY)
        action.setToolTip(tooltip)
        handler = handlers[action_id]
        if action_id != SETTINGS_ID:
            handler = (lambda run=handler: invoke(run, guard))
        action.triggered.connect(lambda checked=False, run=handler: run())


def invoke(handler, guard=None):
    if guard is not None and guard():
        return
    with suspend_timeline_signals():
        handler()


def open_settings():
    options = frameconfig.load()
    dialog = SettingsDialog(options, QApplication.activeWindow())
    if dialog.exec():
        frameconfig.save(dialog.values())


def run_duplicate(linked, lookup, frame_state, settle,
                  clip_end=None, clip_to=None, seek=None, frame_kind=None,
                  goto=None, clip_start=None, now=None, first_frame=None):
    if settle is not None:
        settle()
    if first_frame is not None and first_frame():
        return True
    options = frameconfig.load()
    grow = None
    if (not options["loop_duplicate"] and clip_end is not None
            and clip_to is not None):
        end_before = clip_end()
        if end_before is not None:
            grow = lambda: clip_to(end_before + 1)
    wrap = None
    if options["loop_duplicate"] and goto is not None and clip_start is not None:
        first = clip_start()
        if first is not None:
            wrap = lambda: goto(first)
    return duplicate_frame(
        linked, lookup, frame_state, settle,
        options["loop_duplicate"], grow, seek, frame_kind, wrap, now, goto)


def run_create_blank_frame(lookup, frame_kind, settle, first_frame=None):
    if settle is not None:
        settle()
    if first_frame is not None and first_frame():
        return True
    return create_blank_frame(lookup, frame_kind, settle)


def run_insert_hold_frame(lookup, frame_state, frame_kind, settle, seek=None,
                          clip_end=None, clip_to=None, now=None, goto=None,
                          first_frame=None):
    if settle is not None:
        settle()
    if first_frame is not None and first_frame():
        return True
    target = None
    if now is not None:
        current = now()
        if current is not None:
            target = current + 1
    grow = None
    if clip_end is not None and clip_to is not None:
        end_before = clip_end()
        if end_before is not None:
            grow = lambda: clip_to(end_before + 1)
    return insert_hold_frame(
        lookup, frame_kind, settle, seek, frame_state, grow, goto, target)


def run_move_frame(direction, mirror, frame_state, settle, frame_kind=None):
    if settle is not None:
        settle()
    options = frameconfig.load()
    loop = bool(options.get("loop_move", True))
    if loop and mirror is not None:
        move = lambda move_direction: mirror(move_direction, True)
    else:
        move = mirror
    return move_frame(
        direction, move, frame_state, settle, None, loop, frame_kind)


def run_remove_frame(lookup, frame_kind, settle, clip_end=None, clip_to=None,
                     seek=None, make_unique=None, select=None):
    if settle is not None:
        settle()
    if make_unique is not None:
        unique = make_unique()
        if unique is None:
            return False
        if unique:
            return True
    if select is not None and select() is False:
        return False
    options = frameconfig.load()
    reduce_clip = None
    if options["shrink_clip"] and clip_end is not None and clip_to is not None:
        end_before = clip_end()
        if end_before is not None:
            reduce_clip = lambda: clip_to(end_before - 1)
    return remove_frame(
        lookup, frame_kind, settle, options["shrink_clip"], reduce_clip, seek)
