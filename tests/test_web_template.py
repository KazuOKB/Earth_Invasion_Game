"""ブラウザ版の待機画面テンプレートを確認するテスト。"""

from __future__ import annotations

import ast
from pathlib import Path

PROJECT_ROOT = Path(__file__).parents[1]
TEMPLATE_PATH = PROJECT_ROOT / "web" / "earth-invasion.tmpl"


def test_browser_template_has_visible_loading_message() -> None:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")

    assert 'id="infobox" role="status" aria-live="polite"' in template
    assert 'id="loading-title">侵略準備中' in template
    assert 'id="loading-status">ゲームを読み込んでいます…' in template


def test_browser_template_has_ready_state() -> None:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")

    assert "function set_loading_state(messageKey, ready)" in template
    assert 'style.display = "none"' in template


def test_browser_template_does_not_wait_for_audio_unlock() -> None:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")

    assert "ume_block : 0," in template
    assert "ume_block : {{cookiecutter.ume_block}}," not in template


def test_embedded_python_passes_ascii_message_keys_to_javascript() -> None:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    embedded_python = template.split("# BEGIN BLOCK", maxsplit=1)[0]

    assert embedded_python.isascii()
    assert 'set_loading_state("click_to_start", true)' in embedded_python
    assert 'set_loading_state("preparing", false)' in embedded_python


def test_embedded_python_does_not_pass_japanese_to_javascript() -> None:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    embedded_python = template.split(">#<!--", maxsplit=1)[1]
    embedded_python = embedded_python.split("# BEGIN BLOCK", maxsplit=1)[0]
    parsed = ast.parse(embedded_python)
    string_values = {
        node.value
        for node in ast.walk(parsed)
        if isinstance(node, ast.Constant) and isinstance(node.value, str)
    }

    assert all(value.isascii() for value in string_values)


def test_javascript_maps_message_keys_to_japanese() -> None:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")

    assert '"click_to_start": "画面をクリックしてゲームを始めてください"' in template
    assert '"preparing": "ゲームに必要な機能を準備しています…"' in template
