"""タイトルと結果画面をランキング付きで描画できることを確認する。"""

from __future__ import annotations

import pygame

from earth_invasion.pygame_app.navigation import AppScreen
from earth_invasion.pygame_app.player_name import PlayerNameInput
from earth_invasion.pygame_app.ranking import ScoreEntry
from earth_invasion.pygame_app.screens import draw_result_screen, draw_title_screen
from earth_invasion.pygame_app.volume import VolumeControl


def test_title_and_result_screens_draw_ranking() -> None:
    font_was_initialized = pygame.font.get_init()
    pygame.font.init()
    try:
        surface = pygame.Surface((750, 500))
        background = pygame.Surface((750, 500))
        title_font = pygame.font.Font(None, 72)
        result_font = pygame.font.Font(None, 48)
        text_font = pygame.font.Font(None, 30)
        ranking = tuple(
            ScoreEntry(name=f"PLAYER{index}", score=score)
            for index, score in enumerate((5000, 4000, 3000, 2000, 1000), start=1)
        )

        draw_title_screen(
            surface,
            background,
            title_font,
            text_font,
            VolumeControl(0.0, 0.0),
            ranking,
            "NORMAL",
        )
        player_name = PlayerNameInput()
        draw_result_screen(
            surface,
            background,
            result_font,
            text_font,
            AppScreen.GAME_CLEAR,
            5000,
            ranking,
            player_name,
        )
        player_name.add_text("ACE")
        player_name.confirm()
        draw_result_screen(
            surface,
            background,
            result_font,
            text_font,
            AppScreen.GAME_CLEAR,
            5000,
            ranking,
            player_name,
        )
    finally:
        if not font_was_initialized:
            pygame.font.quit()
