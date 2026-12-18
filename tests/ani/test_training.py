import numpy as np
import pytest

from pooltool.ani.collision import cue_avoid
from pooltool.ani.globals import Global
from pooltool.ani.menu import MenuRegistry
from pooltool.ani.menu._datatypes import MenuButton
from pooltool.ani.modes import Mode
from pooltool.ani.scene import visual
from pooltool.evolution import simulate
from pooltool.ruleset.datatypes import Player
from pooltool.ruleset.training import Drill, Training, make_layout
from pooltool.system.datatypes import multisystem


def test_training_menu(interface):
    try:
        MenuRegistry.show_menu("training")
        menu = MenuRegistry.get_current_menu()
        assert menu is not None
        buttons = [e for e in menu.elements.elements if isinstance(e, MenuButton)]
        assert len(buttons) == len(Drill)
    finally:
        MenuRegistry.hide_all()


@pytest.fixture
def practice(interface, monkeypatch, request):
    drill = request.param
    layout = make_layout(drill)
    game = Training(drill, layout, Player("Solo"))
    monkeypatch.setattr(Global, "game", game)
    multisystem.reset()
    multisystem.append(layout)
    interface.create_scene()
    cue_avoid.init_collisions()
    try:
        Global.mode_mgr.change_mode(Mode.aim)
        yield game
    finally:
        Global.mode_mgr.end_mode()
        interface.close_scene()


@pytest.mark.parametrize("practice", [Drill.FREE], indirect=True)
def test_restore_custom_layout(interface, practice):
    ball = multisystem.active.balls["cue"]
    ball.state.rvw[0, 0] = 0.4
    interface.messenger.send("m")
    ball.state.rvw[0, 0] = 0.5
    interface.messenger.send("backspace")
    assert multisystem.active.balls["cue"].xyz[0] == 0.4
    assert len(multisystem) == 1 and practice.shot_number == 0


@pytest.mark.parametrize("practice", [Drill.STOP], indirect=True)
def test_scored_shot_resets_and_replay_does_not_score_again(practice, engine):
    shot = multisystem.active
    shot.strike(phi=45, V0=2.4, b=-0.13)
    simulate(shot, engine=engine, inplace=True)
    Global.mode_mgr.change_mode(Mode.shot, enter_kwargs={"build_animations": True})
    Global.mode_mgr.change_mode(Mode.aim, exit_kwargs={"key": "advance"})
    assert practice.shot_number == practice.successes == 1
    assert not multisystem.active.simulated
    for k, ball in practice.layout.balls.items():
        np.testing.assert_array_equal(multisystem.active.balls[k].xyz, ball.xyz)

    visual.switch_to_shot(0)
    Global.mode_mgr.change_mode(Mode.shot)
    Global.mode_mgr.change_mode(Mode.aim, exit_kwargs={"key": "advance"})
    assert practice.shot_number == practice.successes == 1
    assert len(multisystem) == 2
