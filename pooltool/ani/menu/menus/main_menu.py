from pooltool.ani.menu._datatypes import BaseMenu, MenuButton, MenuTitle
from pooltool.ani.menu._registry import MenuNavigator
from pooltool.i18n import tr


class MainMenu(BaseMenu):
    name: str = "main_menu"

    def __init__(self) -> None:
        super().__init__()

        self.title = MenuTitle.create(
            text=tr("menu.main"),
        )
        self.new_game_button = MenuButton.create(
            text=tr("menu.new"),
            command=MenuNavigator.go_to_menu("game_setup"),
            description=tr("menu.new_hint"),
        )
        self.settings_button = MenuButton.create(
            text=tr("menu.settings"),
            command=MenuNavigator.go_to_menu("settings"),
            description=tr("menu.settings_hint"),
        )
        self.quit_button = MenuButton.create(
            text=tr("menu.quit"),
            command=MenuNavigator.quit_application,
            description=tr("menu.quit_hint"),
        )

    def populate(self) -> None:
        self.add_title(self.title)
        self.add_button(self.new_game_button)
        self.add_button(
            MenuButton.create(
                text=tr("training.title"),
                command=MenuNavigator.go_to_menu("training"),
                description=tr("training.hint"),
            )
        )
        self.add_button(self.settings_button)
        self.add_button(self.quit_button)
