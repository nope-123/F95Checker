#!/usr/bin/env python
# Headless self-check for the bottom bar search, needs the app's dependencies but opens no window.
# Runs the real calculate_ids() from modules/gui.py, which searches again on each keystroke.
# Run: python test_search.py
from types import SimpleNamespace

from common.structs import Status, Tag, Timestamp, Type
from modules import globals
from modules.gui import MainGUI


def game(id, name, **fields):
    return SimpleNamespace(**{
        "id": id, "name": name, "version": "v1.0", "developer": "", "notes": "", "tags": (), "labels": [],
        "unknown_tags": [], "executables": [], "timeline_events": [], "score": 0.0, "status": Status.Normal,
        "type": Type.RenPy, "tab": None, "archived": False, "selected": False, "added_on": Timestamp(0), **fields,
    })


globals.settings = SimpleNamespace(filter_all_tabs=False, datestamp_format="%d/%m/%Y")
globals.games = {game.id: game for game in (
    game(1, "Alpha", status=Status.Completed, tags=(Tag["2dcg"],)),
    game(2, "Beta", notes="first line\nsecond line", executables=["beta.exe"]),
)}


def search(text):
    gui = SimpleNamespace(
        add_box_text=text, add_box_valid=False, recalculate_ids=True, prev_manual_sort=None, filters=[],
        prev_filters=[], sorts={"list": []}, prev_sorted_ids={}, show_games_ids={}, current_tab=None, reordered=False,
    )
    MainGUI.calculate_ids(gui, "list", SimpleNamespace(specs_dirty=False))
    return gui.show_games_ids[None]


def test_filters():
    assert search("alpha") == [1]
    assert search("status:completed and tag:2dcg") == [1]
    assert search("not status:completed") == [2]


def test_malformed_query_shows_everything():
    # An exception here is not caught by the main loop, it closes the app mid-typing
    for text in ("tags:>a", "exes:>x", "labels:<two", "tags:>(", "recheckuserreq:t"):
        assert search(text) == [1, 2], text


def test_notes_match_past_first_line():
    assert search("first") == [2]
    assert search("second") == [2]
    assert search("notes:second") == [2]


if __name__ == "__main__":
    failed = False
    for name, test in list(vars().items()):
        if name.startswith("test_"):
            try:
                test()
                print("ok ", name)
            except Exception as exc:
                failed = True
                print("FAIL", name, type(exc).__name__, exc)
    raise SystemExit(failed)
