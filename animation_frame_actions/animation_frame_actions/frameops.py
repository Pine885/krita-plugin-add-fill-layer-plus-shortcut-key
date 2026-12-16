COPY_FRAMES = "copy_frames"
COPY_FRAMES_AS_CLONES = "copy_frames_as_clones"
PASTE_FRAMES = "paste_frames"
MIRROR_FRAMES = "mirror_frames"
INSERT_KEYFRAME_RIGHT = "insert_keyframe_right"
REMOVE_FRAMES = "remove_frames"
REMOVE_FRAMES_AND_PULL = "remove_frames_and_pull"
SET_END_TIME = "set_end_time"
ADD_BLANK_FRAME = "add_blank_frame"
ADD_DUPLICATE_FRAME = "add_duplicate_frame"
INSERT_HOLD_FRAME = "insert_hold_frame"
PREVIOUS_KEYFRAME = "previous_keyframe"
MAKE_CLONES_UNIQUE = "make_clones_unique"


def copy_action_id(linked):
    return COPY_FRAMES_AS_CLONES if linked else COPY_FRAMES


def _usable(action):
    return action is not None and action.isEnabled()


def _settle(settle):
    if settle is not None:
        settle()


def _trigger_action(action, settle=None):
    if not _usable(action):
        return False
    action.trigger()
    _settle(settle)
    return True


def _trigger(lookup, action_id, settle=None):
    return _trigger_action(lookup(action_id), settle)


def _reach(step, seek, settle):
    if seek(step) is False:
        return False
    _settle(settle)
    return True


def duplicate_frame(linked, lookup, frame_state=None, settle=None,
                    loop=False, grow=None, seek=None, frame_kind=None,
                    wrap=None, now=None, goto=None):
    kind = frame_kind() if frame_kind is not None else None
    if frame_kind is not None:
        if kind in ("blank", None):
            return False
        if kind in ("hold", "hold_end"):
            if linked:
                return _clone_hold(
                    lookup, frame_state, seek, settle, now, goto)
            return _trigger(lookup, ADD_DUPLICATE_FRAME, settle)
    elif frame_state is not None and frame_state(0) is None:
        return False
    next_state = frame_state(1) if frame_state is not None else None
    at_clip_end = frame_state is not None and next_state is None
    extending = at_clip_end and not loop
    looping = at_clip_end and loop

    if extending and (grow is None or seek is None):
        return False
    if looping and wrap is None:
        return False

    occupied = not at_clip_end and next_state is True

    copy_action = lookup(copy_action_id(linked))
    paste_action = lookup(PASTE_FRAMES)
    insert_action = lookup(INSERT_KEYFRAME_RIGHT)

    if not _usable(copy_action) or not _usable(paste_action):
        return False
    if occupied and not _usable(insert_action):
        return False
    if not occupied and not extending and not looping and seek is None:
        return False

    copy_action.trigger()

    if extending:
        grow()
        if not _reach(1, seek, settle):
            return False
    elif occupied:
        insert_action.trigger()
        _settle(settle)
    elif looping:
        wrap()
        _settle(settle)
    elif not _reach(1, seek, settle):
        return False

    paste_action.trigger()
    _settle(settle)
    return True


def _hold_source(frame_state):
    step = -1
    while True:
        state = frame_state(step)
        if state is None:
            return None
        if state:
            return step
        step -= 1


def _clone_hold(lookup, frame_state, seek, settle, now=None, goto=None):
    copy_action = lookup(COPY_FRAMES_AS_CLONES)
    paste_action = lookup(PASTE_FRAMES)
    if not _usable(copy_action) or not _usable(paste_action):
        return False
    previous_action = lookup(PREVIOUS_KEYFRAME)
    if (_usable(previous_action) and now is not None and goto is not None
            and frame_state is not None):
        target = now()
        if target is not None:
            previous_action.trigger()
            _settle(settle)
            if frame_state(0) is True:
                copy_action.trigger()
                _settle(settle)
                if goto(target) is False:
                    return False
                _settle(settle)
                paste_action.trigger()
                _settle(settle)
                return True
            if goto(target) is False:
                return False
            _settle(settle)
    if frame_state is None or seek is None:
        return False
    source = _hold_source(frame_state)
    if source is None:
        return False
    if not _reach(source, seek, settle):
        return False
    copy_action.trigger()
    if not _reach(-source, seek, settle):
        return False
    paste_action.trigger()
    _settle(settle)
    return True


def create_blank_frame(lookup, frame_kind, settle=None):
    kind = frame_kind()
    if kind not in ("frame", "frame_start", "hold", "hold_end"):
        return False
    if kind in ("hold", "hold_end"):
        return _trigger(lookup, ADD_BLANK_FRAME, settle)
    return _trigger(lookup, INSERT_KEYFRAME_RIGHT, settle)


def insert_hold_frame(lookup, frame_kind, settle=None, seek=None,
                      frame_state=None, grow=None, goto=None, target=None):
    kind = frame_kind()
    if kind not in ("frame", "frame_start", "hold", "hold_end"):
        return False
    if goto is not None and target is not None:
        advance = lambda: goto(target)
    elif seek is not None:
        advance = lambda: seek(1)
    else:
        return False
    if frame_state is not None and frame_state(1) is None:
        if grow is None:
            return False
        grow()
    elif not _trigger(lookup, INSERT_HOLD_FRAME, settle):
        return False
    if advance() is False:
        return False
    _settle(settle)
    return True


def remove_frame(lookup, frame_kind, settle=None, shrink=True, reduce_clip=None,
               seek=None):
    kind = frame_kind()
    if kind == "hold_end":
        if not shrink or seek is None:
            return False
        end_action = lookup(SET_END_TIME)
        if not _usable(end_action):
            return False
        if seek(-1) is False:
            return False
        _settle(settle)
        if _trigger_action(end_action, settle):
            return True
        seek(1)
        _settle(settle)
        return False
    if kind in ("frame", "frame_start"):
        return _trigger(lookup, REMOVE_FRAMES, settle)
    if kind in ("hold", "blank_start"):
        pulled = _trigger(lookup, REMOVE_FRAMES_AND_PULL, settle)
        if pulled and shrink and reduce_clip is not None:
            reduce_clip()
        return pulled
    return False


def shrink_clip(lookup, settle=None):
    return _trigger(lookup, SET_END_TIME, settle)


def first_frame(lookup, settle=None):
    return _trigger(lookup, ADD_DUPLICATE_FRAME, settle)


def move_frame(direction, mirror, frame_state, settle=None, adjust_clip=None,
               loop=False, frame_kind=None):
    if direction == 0 or mirror is None:
        return False

    state = frame_state(0)
    if state is None:
        return False

    target_state = frame_state(direction)
    if state is not True:
        if not loop or target_state is not None or frame_kind is None:
            return False
        if frame_kind() not in ("hold", "hold_end"):
            return False

    if target_state is None and not loop:
        return False

    at_clip_end = None
    if adjust_clip is not None:
        at_clip_end = frame_state(1) is None

    if not mirror(direction):
        return False

    _settle(settle)

    if adjust_clip is not None:
        adjust_clip(direction, at_clip_end, frame_state(1) is False)

    return True
