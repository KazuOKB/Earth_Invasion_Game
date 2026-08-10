"""ランキング用プレイヤー名の入力を確認する。"""

from __future__ import annotations

import pytest

from earth_invasion.pygame_app.player_name import (
    DEFAULT_PLAYER_NAME,
    MAX_PLAYER_NAME_LENGTH,
    PlayerNameInput,
    normalize_player_name,
)


def test_name_input_accepts_simple_characters() -> None:
    player_name = PlayerNameInput()

    player_name.add_text("Ace 01_-")

    assert player_name.text == "Ace 01_-"
    assert player_name.confirm() == "Ace 01_-"
    assert player_name.is_confirmed


def test_name_input_ignores_unsupported_characters_and_limits_length() -> None:
    player_name = PlayerNameInput()

    player_name.add_text("侵略!" + "A" * 20)

    assert player_name.text == "A" * MAX_PLAYER_NAME_LENGTH


def test_empty_name_uses_default() -> None:
    assert normalize_player_name("   ") == DEFAULT_PLAYER_NAME


def test_backspace_and_reset_clear_input_state() -> None:
    player_name = PlayerNameInput()
    player_name.add_text("ACE")
    player_name.backspace()
    player_name.confirm()

    player_name.reset()

    assert player_name.text == ""
    assert not player_name.is_confirmed


def test_invalid_saved_name_is_rejected() -> None:
    with pytest.raises(ValueError, match="半角英数字"):
        normalize_player_name("INVADER!")
