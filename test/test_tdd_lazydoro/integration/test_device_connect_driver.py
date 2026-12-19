import asyncio
import unittest

import pytest

pytest.importorskip('device_connect_edge')

from hamcrest import assert_that, equal_to, has_entries

from tdd_lazydoro.device_connect.driver import LazydoroDriver
from tdd_lazydoro.raspi.build import build
from test_tdd_lazydoro.helpers.mocks import MockDisplay, MockRangeFinder


class LazydoroDriverTestCase(unittest.TestCase):
    TICKS_PER_MINUTE = 60

    def setUp(self) -> None:
        self.rangefinder = MockRangeFinder()
        self.driver = LazydoroDriver(
            lambda listener: build(display=MockDisplay(),
                                   rangefinder=self.rangefinder,
                                   listener=listener,
                                   ticks_per_minute=self.TICKS_PER_MINUTE,
                                   break_time=5))
        self.emitted = []

        async def record(event_name, payload):
            self.emitted.append(event_name)
        self.driver._emit_event_internal = record

    def run_ticks(self, minutes=0, seconds=0):
        async def ticks():
            for _ in range(seconds + minutes * self.TICKS_PER_MINUTE):
                await self.driver.tick()
            await self.driver.listener.drain()
        asyncio.run(ticks())

    def test_is_labelled_for_discovery(self):
        assert_that(LazydoroDriver.device_type, equal_to('pomodoro_timer'))
        assert_that(LazydoroDriver.labels, equal_to({
            'category': ['timer', 'sensor'],
            'location': 'home/office/desk',
            'modality': 'presence',
        }))

    def test_advertises_its_rpcs_and_events(self):
        capabilities = self.driver.capabilities
        function_names = sorted(f.name for f in capabilities.functions)
        event_names = sorted(e.name for e in capabilities.events)
        assert_that(function_names, equal_to(['get_distance', 'get_settings', 'get_state']))
        assert_that(event_names, equal_to(['break_due', 'break_over', 'break_started',
                                           'pomodoro_abandoned', 'pomodoro_started',
                                           'presence_changed']))

    def test_reports_waiting_state_initially(self):
        state = asyncio.run(self.driver.get_state())
        assert_that(state, has_entries({
            'state': 'waiting',
            'present': False,
            'duration_min': 25,
            'break_min': 5,
        }))

    def test_ticks_drive_the_pomodoro_and_emit_events(self):
        self.rangefinder.person_present()
        self.run_ticks(seconds=20)
        self.run_ticks(minutes=10)
        state = asyncio.run(self.driver.get_state())
        assert_that(state, has_entries({
            'state': 'working',
            'present': True,
            'minutes_elapsed': 10,
            'minutes_remaining': 15,
        }))
        assert_that(self.emitted, equal_to(['presence_changed', 'pomodoro_started']))

    def test_reports_distance(self):
        result = asyncio.run(self.driver.get_distance())
        assert_that(result, equal_to({'distance_mm': MockRangeFinder.RANGE_WHEN_PERSON_ABSENT}))

    def test_reports_settings(self):
        result = asyncio.run(self.driver.get_settings())
        assert_that(result, equal_to({'duration_min': 25, 'break_min': 5, 'range_threshold_mm': 500}))


if __name__ == '__main__':
    unittest.main()
