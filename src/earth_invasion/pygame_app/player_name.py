"""ランキングへ保存するプレイヤー名の入力状態。"""

from __future__ import annotations

from dataclasses import dataclass
from string import ascii_letters, digits

DEFAULT_PLAYER_NAME = "PLAYER"
MAX_PLAYER_NAME_LENGTH = 12
ALLOWED_PLAYER_NAME_CHARACTERS = frozenset(ascii_letters + digits + " _-")


def normalize_player_name(value: str) -> str:
    """プレイヤー名を検証し、空なら既定名を返す。"""

    name = value.strip()
    if not name:
        return DEFAULT_PLAYER_NAME
    if len(name) > MAX_PLAYER_NAME_LENGTH:
        raise ValueError(f"nameは{MAX_PLAYER_NAME_LENGTH}文字以下にしてください")
    if any(character not in ALLOWED_PLAYER_NAME_CHARACTERS for character in name):
        raise ValueError("nameには半角英数字、空白、_、-だけを使用できます")
    return name


@dataclass(slots=True)
class PlayerNameInput:
    """結果画面で入力中の名前と確定状態を保持する。"""

    text: str = ""
    confirmed_name: str | None = None

    def add_text(self, text: str) -> None:
        """使用可能な文字だけを最大文字数まで追加する。"""

        if self.is_confirmed:
            return

        available = MAX_PLAYER_NAME_LENGTH - len(self.text)
        accepted = (character for character in text if character in ALLOWED_PLAYER_NAME_CHARACTERS)
        self.text += "".join(accepted)[:available]

    def backspace(self) -> None:
        """末尾の1文字を削除する。"""

        if not self.is_confirmed:
            self.text = self.text[:-1]

    def confirm(self) -> str:
        """現在の名前を確定して返す。"""

        self.confirmed_name = normalize_player_name(self.text)
        return self.confirmed_name

    def reset(self) -> None:
        """次のプレイ用に入力状態を空へ戻す。"""

        self.text = ""
        self.confirmed_name = None

    @property
    def is_confirmed(self) -> bool:
        """名前が確定済みか返す。"""

        return self.confirmed_name is not None
