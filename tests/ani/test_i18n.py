from pathlib import Path
from string import Formatter

import pytest
from panda3d.core import DynamicTextFont, TextNode

from pooltool.ani.fonts import font_paths
from pooltool.ani.menu import MenuRegistry
from pooltool.ani.menu._datatypes import MenuDropdown
from pooltool.config import Settings, settings
from pooltool.game.datatypes import GameType
from pooltool.i18n import _catalog, tr
from pooltool.utils import panda_path


def test_catalogs_and_glyphs():
    en = _catalog("en_US")
    zh = _catalog("zh_CN")
    assert en.keys() == zh.keys()
    node = TextNode("coverage")
    node.setFont(DynamicTextFont(panda_path(font_paths["NotoSansSC"])))
    for key, text in zh.items():
        assert text and en[key]
        assert all(node.hasExactCharacter(c) for c in text if not c.isspace()), key
        assert {f for _, f, _, _ in Formatter().parse(text) if f} == {
            f for _, f, _, _ in Formatter().parse(en[key]) if f
        }, key


def test_legacy_settings_and_fallback(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    path = tmp_path / "general.yaml"
    config = Settings.default()
    config.graphics.fps = 75
    config.save(path)
    path.write_text(
        "".join(
            line
            for line in path.read_text().splitlines(True)
            if not line.strip().startswith("language:")
        )
    )
    loaded = Settings.load(path)
    assert loaded.graphics.fps == 75
    assert loaded.system.language == "zh_CN"
    monkeypatch.setattr(settings.system, "language", "unsupported")
    assert tr("menu.main") == "Main Menu"
    monkeypatch.setattr(settings.system, "language", "zh_CN")
    monkeypatch.delitem(_catalog("zh_CN"), "menu.main")
    assert tr("menu.main") == "Main Menu"
    assert tr("game.win", winner="Alex") == "比赛结束！Alex 获胜！"


def test_language_switch_and_enum_roundtrip(
    interface, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    path = tmp_path / "general.yaml"
    monkeypatch.setattr(settings, "path", path)
    monkeypatch.setattr(settings, "_cache", Settings.default())
    monkeypatch.setattr(settings, "_valid_cache", True)

    def first_dropdown():
        menu = MenuRegistry.get_current_menu()
        assert menu is not None
        return next(
            e.dropdown for e in menu.elements.elements if isinstance(e, MenuDropdown)
        )

    try:
        MenuRegistry.show_menu("settings")
        first_dropdown().set("English")
        assert Settings.load(path).system.language == "en_US"
        assert first_dropdown().get() == "English"
        first_dropdown().set("简体中文")
        assert Settings.load(path).system.language == "zh_CN"
        MenuRegistry.show_menu("game_setup")
        assert first_dropdown().get() == "九球"
        first_dropdown().set("八球")
        assert Settings.load(path).gameplay.game_type is GameType.EIGHTBALL
    finally:
        MenuRegistry.hide_all()
