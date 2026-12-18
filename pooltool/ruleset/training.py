"""Single-player drills on a seven-foot pocket table."""

from __future__ import annotations

import numpy as np

import pooltool.constants as const
from pooltool.events import EventType
from pooltool.game.datatypes import GameType
from pooltool.layouts import get_rack
from pooltool.objects.cue.datatypes import Cue
from pooltool.objects.table.collection import TableName, prebuilt_specs
from pooltool.objects.table.datatypes import Table
from pooltool.ruleset.datatypes import BallInHandOptions, Player, ShotConstraints
from pooltool.ruleset.sandbox import _RulelessMode
from pooltool.ruleset.utils import (
    get_pocketed_ball_ids_during_shot,
    is_ball_pocketed_in_pocket,
    respot,
)
from pooltool.system.datatypes import System
from pooltool.utils.strenum import StrEnum, auto


class Drill(StrEnum):
    FREE = auto()
    STRAIGHT = auto()
    CUT = auto()
    STOP = auto()
    FOLLOW = auto()
    DRAW = auto()


def make_layout(drill: Drill) -> System:
    table = Table.from_table_specs(prebuilt_specs(TableName.SEVEN_FOOT_SHOWOOD))
    balls = get_rack(GameType.NINEBALL, table)
    cue = Cue.from_game_type(GameType.NINEBALL)
    if drill == Drill.FREE:
        return System(table=table, balls=balls, cue=cue)

    system = System(table=table, balls={k: balls[k] for k in ("cue", "1")}, cue=cue)
    # Build the straight line backwards from the centre of the far right pocket.
    direction = np.array([1.0, 1.0])
    direction /= np.linalg.norm(direction)
    target = table.pockets["rt"].center[:2] - 0.56 * direction
    start = target - (0.60 if drill == Drill.STRAIGHT else 0.43) * direction
    if drill == Drill.CUT:
        start[0] += 0.21
    respot(system, "1", *target)
    respot(system, "cue", *start)
    return system


class Training(_RulelessMode):
    def __init__(self, drill: Drill, layout: System, player: Player):
        self.drill = drill
        self.layout = layout.copy()
        self.successes = 0
        self.streak = 0
        self.last_result: bool | None = None
        self.feedback = ""
        self.distance_cm = 0.0
        super().__init__([player])

    def initial_shot_constraints(self) -> ShotConstraints:
        if self.drill == Drill.FREE:
            return super().initial_shot_constraints()
        return ShotConstraints(
            ball_in_hand=BallInHandOptions.NONE,
            movable=[],
            cueable=["cue"],
            hittable=("1",),
            call_shot=False,
        )

    def _evaluate(self, shot: System) -> bool:
        cue = shot.balls[shot.cue.cue_ball_id]
        self.feedback = ""
        if cue.state.s in const.out_of_play:
            self.feedback = "scratch"
            return False
        if self.drill == Drill.FREE:
            return bool(get_pocketed_ball_ids_during_shot(shot))
        if not is_ball_pocketed_in_pocket(shot, "1", "rt"):
            self.feedback = "target"
            return False
        if self.drill in (Drill.STRAIGHT, Drill.CUT):
            return True

        # Measure travel from the cue ball centre at impact, not the object ball.
        contact = next(e for e in shot.events if e.event_type == EventType.BALL_BALL)
        impact = contact.get_ball("cue").xyz[:2]
        travel = cue.xyz[:2] - impact
        if self.drill == Drill.STOP:
            self.feedback = "offset"
            self.distance_cm = float(np.linalg.norm(travel)) * 100
            return self.distance_cm <= 9
        axis = self.layout.balls["1"].xyz[:2] - self.layout.balls["cue"].xyz[:2]
        forward = float(travel @ (axis / np.linalg.norm(axis)))
        self.feedback = "travel"
        self.distance_cm = forward * 100
        return forward >= 0.15 if self.drill == Drill.FOLLOW else forward <= -0.12

    def process_shot(self, shot: System) -> None:
        # A scratch must be counted before sandbox rules return the cue ball.
        self.last_result = self._evaluate(shot)
        self.successes += int(self.last_result)
        self.streak = self.streak + 1 if self.last_result else 0
        self.shot_info = self.build_shot_info(shot)
        if self.drill == Drill.FREE:
            self.respot_balls(shot)
