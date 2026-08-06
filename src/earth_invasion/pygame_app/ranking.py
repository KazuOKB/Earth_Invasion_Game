"""上位スコアをローカルのJSONへ保存する。"""

from __future__ import annotations

import json
from collections.abc import Iterable
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path
from typing import TypeGuard

from earth_invasion.pygame_app.player_name import DEFAULT_PLAYER_NAME, normalize_player_name

RANKING_LIMIT = 5


def default_ranking_path() -> Path:
    """通常起動でランキングを保存する場所を返す。"""

    try:
        return Path.home() / ".earth_invasion" / "ranking.json"
    except (OSError, RuntimeError):
        return Path("ranking.json")


@dataclass(frozen=True, slots=True)
class ScoreEntry:
    """ランキングへ表示するプレイヤー名とスコア。"""

    name: str
    score: int


@dataclass(slots=True)
class ScoreRanking:
    """上位5件のスコアを読み書きする。"""

    path: Path
    entries: tuple[ScoreEntry, ...] = ()

    @classmethod
    def load(cls, path: Path | None = None) -> ScoreRanking:
        """保存済みランキングを読む。壊れている場合は空で始める。"""

        ranking_path = path if path is not None else default_ranking_path()
        try:
            value: object = json.loads(ranking_path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return cls(path=ranking_path)

        if not isinstance(value, list):
            return cls(path=ranking_path)

        entries = [entry for item in value if (entry := _parse_entry(item)) is not None]
        return cls(path=ranking_path, entries=_top_entries(entries))

    def record(self, score: int, name: str = DEFAULT_PLAYER_NAME) -> None:
        """0より大きいスコアを追加し、上位5件だけを上書き保存する。"""

        if isinstance(score, bool) or not isinstance(score, int) or score < 0:
            raise ValueError("scoreは0以上の整数にしてください")
        if score == 0:
            return

        entry = ScoreEntry(name=normalize_player_name(name), score=score)
        updated_entries = _top_entries((*self.entries, entry))
        if updated_entries == self.entries:
            return

        self.entries = updated_entries
        self._save()

    @property
    def scores(self) -> tuple[int, ...]:
        """ランキングのスコアだけを返す。"""

        return tuple(entry.score for entry in self.entries)

    def _save(self) -> None:
        temporary_path = self.path.with_suffix(f"{self.path.suffix}.tmp")
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temporary_path.write_text(
                json.dumps(
                    [{"name": entry.name, "score": entry.score} for entry in self.entries],
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            temporary_path.replace(self.path)
        except OSError:
            with suppress(OSError):
                temporary_path.unlink(missing_ok=True)


def _is_valid_score(value: object) -> TypeGuard[int]:
    return not isinstance(value, bool) and isinstance(value, int) and value > 0


def _parse_entry(value: object) -> ScoreEntry | None:
    if _is_valid_score(value):
        return ScoreEntry(name=DEFAULT_PLAYER_NAME, score=value)
    if not isinstance(value, dict):
        return None

    name = value.get("name")
    score = value.get("score")
    if not isinstance(name, str) or not _is_valid_score(score):
        return None

    try:
        normalized_name = normalize_player_name(name)
    except ValueError:
        return None
    return ScoreEntry(name=normalized_name, score=score)


def _top_entries(entries: Iterable[ScoreEntry]) -> tuple[ScoreEntry, ...]:
    return tuple(sorted(entries, key=lambda entry: entry.score, reverse=True)[:RANKING_LIMIT])
