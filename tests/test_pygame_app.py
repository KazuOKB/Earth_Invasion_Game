"""Pygameアプリケーションの最小起動テスト。"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

import pygame
import pytest

from earth_invasion.configuration import (
    ApplicationConfig,
    load_application_config,
    load_playable_configs,
)
from earth_invasion.gameplay.session import GameSession
from earth_invasion.gameplay.status import GameStatus
from earth_invasion.pygame_app.assets import GameImages
from earth_invasion.pygame_app.audio import AudioPlayer
from earth_invasion.pygame_app.effects import DamageFlash
from earth_invasion.pygame_app.fixed_step import FixedTimeStep
from earth_invasion.pygame_app.navigation import AppScreen
from earth_invasion.pygame_app.player_name import PlayerNameInput
from earth_invasion.pygame_app.ranking import ScoreEntry
from earth_invasion.pygame_app.session_factory import create_game_session


def test_application_runs_one_frame(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    text_input_was_stopped = False

    def remember_text_input_stop() -> None:
        nonlocal text_input_was_stopped
        text_input_was_stopped = True

    monkeypatch.setattr(pygame.key, "stop_text_input", remember_text_input_stop)

    from earth_invasion.pygame_app.app import PygameApplication

    app = PygameApplication(
        {"test": load_application_config("test")},
        initial_profile="test",
        ranking_path=tmp_path / "ranking.json",
    )

    assert app.run(frame_limit=1) == 0
    assert text_input_was_stopped


def test_application_async_api_runs_one_frame(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")

    from earth_invasion.pygame_app.app import PygameApplication

    app = PygameApplication(
        {"test": load_application_config("test")},
        initial_profile="test",
        ranking_path=tmp_path / "ranking.json",
    )

    assert asyncio.run(app.run_async(frame_limit=1)) == 0


def test_browser_does_not_stop_text_input(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    monkeypatch.setattr("earth_invasion.pygame_app.app.sys.platform", "emscripten")

    def fail_if_called() -> None:
        raise AssertionError("stop_text_input should not be called")

    monkeypatch.setattr(pygame.key, "stop_text_input", fail_if_called)

    from earth_invasion.pygame_app.app import PygameApplication

    app = PygameApplication(
        {"test": load_application_config("test")},
        initial_profile="test",
        ranking_path=tmp_path / "ranking.json",
    )

    assert asyncio.run(app.run_async(frame_limit=1)) == 0


def test_title_difficulty_selects_hard_profile(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    events_were_sent = False

    def select_hard_and_start() -> list[pygame.event.Event]:
        nonlocal events_were_sent
        if events_were_sent:
            return []
        events_were_sent = True
        return [
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d),
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN),
        ]

    monkeypatch.setattr(pygame.event, "get", select_hard_and_start)

    from earth_invasion.pygame_app import app as app_module
    from earth_invasion.pygame_app.app import PygameApplication

    created_profiles: list[str] = []
    original_factory = create_game_session

    def remember_profile(
        config: ApplicationConfig,
        images: GameImages,
    ) -> GameSession:
        created_profiles.append(config.stage.profile)
        return original_factory(config, images)

    monkeypatch.setattr(app_module, "create_game_session", remember_profile)
    app = PygameApplication(
        load_playable_configs(),
        ranking_path=tmp_path / "ranking.json",
    )

    assert app.run(frame_limit=1) == 0
    assert created_profiles == ["normal", "hard"]


def test_test_profile_result_is_saved_to_ranking(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    ranking_path = tmp_path / "ranking.json"
    event_batch = 0
    result_score: int | None = None

    def start_then_enter_name() -> list[pygame.event.Event]:
        nonlocal event_batch
        event_batch += 1
        if event_batch == 1:
            return [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)]
        if event_batch == 2:
            return [
                pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a, unicode="A"),
                pygame.event.Event(pygame.KEYDOWN, key=pygame.K_c, unicode="C"),
                pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e, unicode="E"),
                pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, unicode="\r"),
            ]
        return []

    monkeypatch.setattr(pygame.event, "get", start_then_enter_name)

    from earth_invasion.pygame_app import app as app_module
    from earth_invasion.pygame_app.app import PygameApplication

    def finish_game_with_score(
        application: PygameApplication,
        session: GameSession,
        fixed_time_step: FixedTimeStep,
        audio_player: AudioPlayer,
        damage_flash: DamageFlash,
        elapsed_seconds: float,
    ) -> None:
        del application, fixed_time_step, audio_player, damage_flash, elapsed_seconds
        session.score = 500
        session.status = GameStatus.GAME_OVER

    monkeypatch.setattr(PygameApplication, "_update_gameplay", finish_game_with_score)

    def remember_result_score(
        surface: pygame.Surface,
        background: pygame.Surface,
        title_font: pygame.font.Font,
        text_font: pygame.font.Font,
        screen: AppScreen,
        score: int,
        ranking_entries: tuple[ScoreEntry, ...],
        player_name: PlayerNameInput,
    ) -> None:
        nonlocal result_score
        del surface, background, title_font, text_font, screen, ranking_entries, player_name
        result_score = score

    monkeypatch.setattr(app_module, "draw_result_screen", remember_result_score)
    app = PygameApplication(
        {"test": load_application_config("test")},
        initial_profile="test",
        ranking_path=ranking_path,
    )

    assert app.run(frame_limit=2) == 0
    assert result_score == 500
    assert json.loads(ranking_path.read_text(encoding="utf-8")) == [{"name": "ACE", "score": 500}]
