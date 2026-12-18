from pooltool.ani.menu._registry import MenuNavigator, MenuRegistry
from pooltool.ani.menu.menus.game_setup import GameSetupMenu
from pooltool.ani.menu.menus.main_menu import MainMenu
from pooltool.ani.menu.menus.settings import SettingsMenu
from pooltool.ani.menu.menus.training import TrainingMenu

MenuRegistry.register(TrainingMenu)
MenuRegistry.register(GameSetupMenu)
MenuRegistry.register(MainMenu)
MenuRegistry.register(SettingsMenu)

__all__ = [
    "MenuNavigator",
    "MenuRegistry",
]
