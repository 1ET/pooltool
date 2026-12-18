import numpy as np
import pytest

from pooltool.evolution import simulate
from pooltool.ruleset.datatypes import Player
from pooltool.ruleset.training import Drill, Training, make_layout


@pytest.mark.parametrize(
    ("drill", "phi", "power", "spin"),
    [
        (Drill.STRAIGHT, 45, 2.4, 0),
        (Drill.CUT, 78.5, 1.8, 0),
        (Drill.STOP, 45, 2.4, -0.13),
        (Drill.FOLLOW, 45, 2.4, 0.03),
        (Drill.DRAW, 45, 1.8, -0.5),
    ],
)
def test_drill_can_be_completed_and_repeated(engine, drill, phi, power, spin):
    shot = make_layout(drill)
    game = Training(drill, shot, Player("Solo"))
    start = shot.balls["cue"].xyz.copy()
    assert game.shot_constraints.movable == []
    for _ in range(2):
        shot = game.layout.copy()
        shot.strike(phi=phi, V0=power, b=spin)
        simulate(shot, engine=engine, inplace=True)
        game.process_and_advance(shot)
        assert game.last_result
        assert not game.shot_info.game_over
        np.testing.assert_array_equal(game.layout.balls["cue"].xyz, start)
    assert game.successes == game.streak == game.shot_number == 2

    miss = game.layout.copy()
    miss.strike(phi=180, V0=0.5)
    simulate(miss, engine=engine, inplace=True)
    game.process_and_advance(miss)
    assert not game.last_result
    assert game.streak == 0 and game.successes == 2 and game.shot_number == 3


def test_follow_requires_position_and_no_scratch(engine):
    layout = make_layout(Drill.FOLLOW)
    game = Training(Drill.FOLLOW, layout, Player("Solo"))
    for spin, feedback in [(-0.13, "travel"), (0.25, "scratch")]:
        shot = layout.copy()
        shot.strike(phi=45, V0=2.4, b=spin)
        simulate(shot, engine=engine, inplace=True)
        game.process_and_advance(shot)
        assert not game.last_result
        assert game.feedback == feedback


def test_free_practice_has_no_ball_restrictions():
    layout = make_layout(Drill.FREE)
    game = Training(Drill.FREE, layout, Player("Solo"))
    assert len(layout.balls) == 10
    assert game.shot_constraints.movable is None
    assert game.shot_constraints.cueable is None
    assert len(game.players) == 1
