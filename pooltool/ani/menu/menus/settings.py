from collections.abc import Callable

from pooltool.ani.globals import Global
from pooltool.ani.menu._datatypes import (
    BaseMenu,
    MenuBackButton,
    MenuDropdown,
    MenuHeader,
    MenuTitle,
)
from pooltool.ani.menu._factory import create_elements_from_dataclass
from pooltool.ani.menu._registry import MenuNavigator, MenuRegistry
from pooltool.config import settings
from pooltool.i18n import LANGUAGES, language, tr


def _fps_wrap(func: Callable[[str], None]) -> Callable[[str], None]:
    def inner(value: str) -> None:
        func(value)
        Global.clock.setFrameRate(settings.graphics.fps)

    return inner


class SettingsMenu(BaseMenu):
    name: str = "settings"

    def __init__(self) -> None:
        super().__init__()

        self.title = MenuTitle.create(text=tr("menu.settings"))
        self.back_button = MenuBackButton.create(MenuNavigator.go_to_menu("main_menu"))

    def populate(self) -> None:
        self.add_back_button(self.back_button)
        self.add_title(self.title)

        def change_language(label: str) -> None:
            code = codes[label]
            if code != language():
                with settings.write() as config:
                    config.system.language = code
                MenuRegistry.show_menu(self.name)

        codes = {label: code for code, label in LANGUAGES.items()}
        self.add_element(
            MenuDropdown.create(
                name=tr("menu.language"),
                options=list(codes),
                initial_selection=LANGUAGES[language()],
                command=change_language,
                button_font="NotoSansSC",
            )
        )

        self.add_header(MenuHeader.create(text=tr("menu.graphics")))
        for element, field in create_elements_from_dataclass(settings.graphics):
            if field.name == "fps":
                # Patch the FPS function
                entry = element.direct_entry
                entry["command"] = _fps_wrap(entry["command"])

            self.add_element(element)

        self.add_header(MenuHeader.create(text=tr("menu.audio")))
        for element, _ in create_elements_from_dataclass(settings.audio):
            self.add_element(element)
