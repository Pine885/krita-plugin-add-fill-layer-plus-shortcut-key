import os
import krita

from .actions import create_actions, install_action_files
from .frameops import ADD_DUPLICATE_FRAME, MAKE_CLONES_UNIQUE, MIRROR_FRAMES, first_frame
from .qt_compat import (
    CLEAR_AND_SELECT, HORIZONTAL, META_CALL, QCoreApplication, QItemSelection,
    QMetaObject, QTableView, SELECT)

ACTIVE_LAYER_ROLE = 368
ACTIVE_FRAME_ROLE = 357
SCRUB_TO_ROLE = 358
CLONE_COUNT_ROLE = 360
SCRUB_SEEK_FLAGS = 3


def _target():
    document = krita.Krita.instance().activeDocument()
    node = document.activeNode() if document is not None else None
    if node is None or node.type() != "paintlayer":
        return None
    window = krita.Krita.instance().activeWindow()
    view = window.activeView() if window is not None else None
    if view is not None and len(view.selectedNodes()) > 1:
        return None
    return document, node


def _frame_state(offset):
    try:
        target = _target()
        if target is None:
            return None
        document, node = target
        time = document.currentTime() + offset
        start = document.fullClipRangeStartTime()
        end = document.fullClipRangeEndTime()
        if time < start or time > end:
            return None
        return bool(node.hasKeyframeAtTime(time))
    except Exception:
        return None


def _frame_kind():
    try:
        target = _target()
        if target is None:
            return None
        document, node = target
        time = document.currentTime()
        start = document.fullClipRangeStartTime()
        end = document.fullClipRangeEndTime()
        if time < start or time > end:
            return None
        if node.hasKeyframeAtTime(time):
            return "frame_start" if time == start else "frame"
        for earlier in range(time - 1, start - 1, -1):
            if node.hasKeyframeAtTime(earlier):
                return "hold_end" if time == end else "hold"
        if time == start:
            for later in range(time + 1, end + 1):
                if node.hasKeyframeAtTime(later):
                    return "blank_start"
        return "blank"
    except Exception:
        return None


def _hold_owner(node, time, start):
    try:
        for earlier in range(time - 1, start - 1, -1):
            if node.hasKeyframeAtTime(earlier):
                return earlier
    except Exception:
        pass
    return None


def _clip_end():
    try:
        document = krita.Krita.instance().activeDocument()
        return None if document is None else document.fullClipRangeEndTime()
    except Exception:
        return None


def _clip_start():
    try:
        document = krita.Krita.instance().activeDocument()
        return None if document is None else document.fullClipRangeStartTime()
    except Exception:
        return None


def _clip_to(target):
    try:
        document = krita.Krita.instance().activeDocument()
        if document is None:
            return
        if target < document.fullClipRangeStartTime():
            return
        document.setFullClipRangeEndTime(target)
        _settle_jobs()
    except Exception:
        pass


def _now():
    try:
        document = krita.Krita.instance().activeDocument()
        return None if document is None else document.currentTime()
    except Exception:
        return None


def _activate_frame(model, target):
    model.setHeaderData(target, HORIZONTAL, True, ACTIVE_FRAME_ROLE)
    model.setHeaderData(
        target, HORIZONTAL, SCRUB_SEEK_FLAGS, SCRUB_TO_ROLE)


def _goto(target):
    try:
        found = _timeline()
        if found is None:
            return False
        _activate_frame(found[1], target)
        return True
    except Exception:
        return False


def _seek(offset):
    try:
        document = krita.Krita.instance().activeDocument()
        if document is None:
            return False
        _settle_jobs()
        return _goto(document.currentTime() + offset)
    except Exception:
        return False


def _settle_jobs():
    try:
        document = krita.Krita.instance().activeDocument()
        if document is not None:
            document.waitForDone()
    except Exception:
        pass
    try:
        QCoreApplication.sendPostedEvents(None, META_CALL)
    except Exception:
        pass


def _timeline():
    window = krita.Krita.instance().activeWindow()
    if window is None:
        return None
    for view in window.qwindow().findChildren(QTableView):
        model = view.model()
        if model is None:
            continue
        if "KisAnimTimelineFramesModel" not in model.metaObject().className():
            continue
        for row in range(model.rowCount()):
            if model.index(row, 0).data(ACTIVE_LAYER_ROLE):
                return view, model, row
    return None


def _multi_frame_selection():
    try:
        found = _timeline()
        if found is None:
            return False
        view, model, row = found
        columns = set()
        for index in view.selectionModel().selectedIndexes():
            if index.row() != row:
                continue
            columns.add(index.column())
            if len(columns) > 1:
                return True
        return False
    except Exception:
        return False


def _current_cell():
    found = _timeline()
    document = krita.Krita.instance().activeDocument()
    if found is None or document is None:
        return None
    view, model, row = found
    index = model.index(row, document.currentTime())
    if not index.isValid():
        return None
    return view, model, row, index


def _select_current():
    try:
        cell = _current_cell()
        if cell is None:
            return False
        view, model, row, index = cell
        view.selectionModel().setCurrentIndex(index, CLEAR_AND_SELECT)
        QMetaObject.invokeMethod(view, "slotUpdateFrameActions")
        return True
    except Exception:
        return False


def _make_unique():
    try:
        cell = _current_cell()
        if cell is None:
            return None
        view, model, row, index = cell
        if int(index.data(CLONE_COUNT_ROLE) or 0) <= 0:
            return False
        action = krita.Krita.instance().action(MAKE_CLONES_UNIQUE)
        if action is None:
            return None
        view.selectionModel().setCurrentIndex(index, CLEAR_AND_SELECT)
        QMetaObject.invokeMethod(view, "slotUpdateFrameActions")
        if not action.isEnabled():
            return None
        action.trigger()
        _settle_jobs()
        return True
    except Exception:
        return None


def _mirror_move(direction, loop=False):
    try:
        document = krita.Krita.instance().activeDocument()
        if document is None:
            return False
        action = krita.Krita.instance().action(MIRROR_FRAMES)
        if action is None:
            return False
        found = _timeline()
        if found is None:
            return False
        view, model, row = found
        source = document.currentTime()
        target = source + direction
        wrapped = False
        if loop:
            start = document.fullClipRangeStartTime()
            end = document.fullClipRangeEndTime()
            if target > end:
                target = start
                wrapped = True
            elif target < start:
                target = end
                wrapped = True
        if target == source:
            return False
        source_index = model.index(row, source)
        target_index = model.index(row, target)
        if not source_index.isValid() or not target_index.isValid():
            return False
        node = document.activeNode()
        selection = view.selectionModel()
        if wrapped and node is not None:
            start = document.fullClipRangeStartTime()
            for column, other, index in (
                    (target, source, target_index),
                    (source, target, source_index)):
                if node.hasKeyframeAtTime(column):
                    continue
                owner = _hold_owner(node, column, start)
                if owner is None or owner == other:
                    continue
                fill = krita.Krita.instance().action(ADD_DUPLICATE_FRAME)
                if fill is None:
                    continue
                selection.setCurrentIndex(index, CLEAR_AND_SELECT)
                QMetaObject.invokeMethod(view, "slotUpdateFrameActions")
                if not fill.isEnabled():
                    continue
                fill.trigger()
                _settle_jobs()
        selection.select(
            QItemSelection(source_index, source_index), CLEAR_AND_SELECT)
        selection.select(
            QItemSelection(target_index, target_index), SELECT)
        QMetaObject.invokeMethod(view, "slotUpdateFrameActions")
        if not action.isEnabled():
            selection.setCurrentIndex(source_index, CLEAR_AND_SELECT)
            return False
        action.trigger()
        _settle_jobs()
        if node is None or not node.hasKeyframeAtTime(target):
            selection.setCurrentIndex(source_index, CLEAR_AND_SELECT)
            return False
        selection.setCurrentIndex(target_index, CLEAR_AND_SELECT)
        _activate_frame(model, target)
        _settle_jobs()
        return True
    except Exception:
        return False


def _first_frame():
    try:
        target = _target()
        if target is None:
            return False
        document, node = target
        if node.animated() or not node.visible() or node.locked():
            return False
        time = document.currentTime()
        if time < document.fullClipRangeStartTime():
            return False
        if time > document.fullClipRangeEndTime():
            _clip_to(time)
        found = _timeline()
        if found is None:
            return False
        view, model, row = found
        index = model.index(row, time)
        if not index.isValid() and hasattr(model, "setLastVisibleFrame"):
            model.setLastVisibleFrame(time)
            index = model.index(row, time)
        if not index.isValid():
            return False
        view.selectionModel().setCurrentIndex(index, CLEAR_AND_SELECT)
        QMetaObject.invokeMethod(view, "slotUpdateFrameActions")
        if not first_frame(krita.Krita.instance().action, _settle_jobs):
            return False
        node = document.activeNode()
        if node is None or not node.animated():
            return False
        return bool(node.hasKeyframeAtTime(time))
    except Exception:
        return False


class AnimationFrameActionsExtension(krita.Extension):

    def __init__(self, parent):
        super().__init__(parent)

    def setup(self):
        install_action_files(os.path.dirname(__file__))

    def createActions(self, window):
        create_actions(
            window, krita.Krita.instance().action, _frame_state, _frame_kind,
            _settle_jobs, _seek, _mirror_move, _clip_end,
            _clip_to, _now, _goto, _clip_start,
            make_unique=_make_unique, guard=_multi_frame_selection,
            select=_select_current, first_frame=_first_frame)
