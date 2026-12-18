from functools import partial

from pooltool.ani.globals import Global
from pooltool.ani.menu._datatypes import BaseMenu, MenuBackButton, MenuButton, MenuTitle
from pooltool.ani.menu._registry import MenuNavigator
from pooltool.i18n import tr
from pooltool.ruleset.training import Drill


class TrainingMenu(BaseMenu):
    name = "training"

    def populate(self) -> None:
        self.add_back_button(
            MenuBackButton.create(MenuNavigator.go_to_menu("main_menu"))
        )
        self.add_title(MenuTitle.create(text=tr("training.title")))
        for drill in Drill:
            self.add_button(
                MenuButton.create(
                    text=tr(f"training.{drill}"),
                    description=tr(f"training.{drill}.goal"),
                    command=partial(Global.base.messenger.send, "enter-game", [drill]),
                )
            )
