import unittest

from hamcrest import assert_that, equal_to

from tdd_lazydoro.clockwatcher import ClockWatcher
from tdd_lazydoro.display_adapter import DisplayAdapter
from tdd_lazydoro.pomodoro import Pomodoro
from test_tdd_lazydoro.helpers.mocks import MockDisplay, MockRangeFinder, RecordingListener


class PomodoroEventsTestCase(unittest.TestCase):
    TICKS_PER_MINUTE = 60

    def setUp(self) -> None:
        self.listener = RecordingListener()
        self.rangefinder = MockRangeFinder()
        self.pomodoro = Pomodoro(DisplayAdapter(MockDisplay()),
                                 duration=25,
                                 break_time=3,
                                 ticks_per_minute=self.TICKS_PER_MINUTE,
                                 listener=self.listener)
        self.watcher = ClockWatcher(self.rangefinder, self.pomodoro)

    def wait(self, minutes=0, seconds=0):
        for _ in range(seconds + minutes * self.TICKS_PER_MINUTE):
            self.watcher.tick()

    def test_full_cycle_emits_events_in_order(self):
        self.rangefinder.person_present()
        self.wait(seconds=20)
        self.wait(minutes=25)
        self.rangefinder.person_absent()
        self.wait(seconds=20)
        self.wait(minutes=3)
        assert_that(self.listener.names(), equal_to([
            'presence_changed',
            'pomodoro_started',
            'break_due',
            'presence_changed',
            'break_started',
            'break_over',
        ]))

    def test_event_payloads(self):
        self.rangefinder.person_present()
        self.wait(seconds=20)
        assert_that(self.listener.events[0], equal_to(('presence_changed', {'present': True})))
        assert_that(self.listener.last(), equal_to(('pomodoro_started', {'duration_min': 25})))
        self.wait(minutes=25)
        assert_that(self.listener.last(), equal_to(('break_due', {'minutes_worked': 25})))
        self.rangefinder.person_absent()
        self.wait(seconds=20)
        assert_that(self.listener.last(), equal_to(('break_started', {'break_min': 3})))

    def test_leaving_early_abandons_the_pomodoro(self):
        self.rangefinder.person_present()
        self.wait(seconds=20)
        self.wait(minutes=10)
        self.rangefinder.person_absent()
        self.wait(seconds=20)
        assert_that(self.listener.last(), equal_to(('pomodoro_abandoned', {'minutes_worked': 10})))

    def test_break_lasts_break_time_not_five_minutes(self):
        self.rangefinder.person_present()
        self.wait(seconds=20)
        self.wait(minutes=25)
        self.rangefinder.person_absent()
        self.wait(seconds=20)
        self.wait(minutes=3)
        assert_that(self.listener.last(), equal_to(('break_over', {})))
        assert_that(self.pomodoro.state, equal_to(Pomodoro.WAITING))

    def test_listener_is_optional(self):
        pomodoro = Pomodoro(DisplayAdapter(MockDisplay()))
        pomodoro.person_arrives()
        assert_that(pomodoro.state, equal_to(Pomodoro.WORKING))


if __name__ == '__main__':
    unittest.main()
