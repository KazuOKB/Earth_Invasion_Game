"""タイトル画面の難易度選択を確認する。"""

from __future__ import annotations

import pytest

from earth_invasion.pygame_app.difficulty import DifficultyControl


def test_difficulty_cycles_through_all_profiles() -> None:
    control = DifficultyControl(("normal", "hard", "test"), "normal")

    control.select_next()
    assert control.selected == "hard"
    assert control.label == "HARD"

    control.select_next()
    assert control.selected == "test"
    assert control.label == "TEST"

    control.select_next()
    assert control.selected == "normal"


def test_selected_difficulty_must_exist() -> None:
    with pytest.raises(ValueError, match="見つかりません"):
        DifficultyControl(("normal", "hard"), "unknown")
