from pooltool.ani.menu._datatypes import (
    BaseMenu,
    MenuBackButton,
    MenuButton,
    MenuHeader,
    MenuTitle,
)
from pooltool.ani.menu._factory import create_elements_from_dataclass
from pooltool.ani.menu._registry import MenuNavigator
from pooltool.config import settings
from pooltool.i18n import tr


class GameSetupMenu(BaseMenu):
    name: str = "game_setup"

    def __init__(self) -> None:
        super().__init__()

        self.title = MenuTitle.create(text=tr("menu.new"))
        self.back_button = MenuBackButton.create(MenuNavigator.go_to_menu("main_menu"))
        self.play_now_button = MenuButton.create(
            text=tr("menu.start"),
            command=MenuNavigator.enter_game,
            description=tr("menu.start_hint"),
        )

    def populate(self) -> None:
        self.add_back_button(self.back_button)

        self.add_title(self.title)
        self.add_header(MenuHeader.create(text=tr("menu.play")))
        self.add_button(self.play_now_button)

        self.add_header(MenuHeader.create(text=tr("menu.options")))
        for element, _ in create_elements_from_dataclass(settings.gameplay):
            self.add_element(element)
