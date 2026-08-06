"""タイトル画面で選ぶ難易度を管理する。"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class DifficultyControl:
    """利用可能な難易度と現在の選択を保持する。"""

    profiles: tuple[str, ...]
    selected: str

    def __post_init__(self) -> None:
        if not self.profiles:
            raise ValueError("難易度を1つ以上指定してください")
        if len(set(self.profiles)) != len(self.profiles):
            raise ValueError("難易度を重複させないでください")
        if self.selected not in self.profiles:
            raise ValueError(f"選択中の難易度が見つかりません: {self.selected}")

    def select_next(self) -> None:
        """次の難易度を選ぶ。末尾では先頭へ戻る。"""

        current_index = self.profiles.index(self.selected)
        next_index = (current_index + 1) % len(self.profiles)
        self.selected = self.profiles[next_index]

    @property
    def label(self) -> str:
        """画面表示用の難易度名を返す。"""

        return self.selected.upper()
