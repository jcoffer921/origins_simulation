"""The checks of tests/test_days.py in a world that saves the hours of each post (J1)."""
import unittest

from origin.world.region import PRESET_VERSION
from tests import test_days


class WholeWorlds(test_days.WholeWorlds):
    preset = PRESET_VERSION
    # About the hours of the draft rule. tests/test_shifts.py has those that are saved.
    test_somebody_keeps_their_hours_when_a_colleague_leaves = None
    test_whoever_comes_next_is_there_before_the_others_leave = None
    test_four_people_can_keep_evenings_and_nights_all_week = None


class TheSameAnswer(test_days.TheSameAnswer):
    preset = PRESET_VERSION


if __name__ == "__main__":
    unittest.main()
