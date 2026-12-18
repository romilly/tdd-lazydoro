import asyncio
import unittest

from hamcrest import assert_that, equal_to

from tdd_lazydoro.device_connect.emitting_listener import EmittingListener


class FakeEmitter:
    """Stands in for the driver's async @emit methods."""
    def __init__(self):
        self.emitted = []

    def __getattr__(self, name):
        async def emit(**kwargs):
            self.emitted.append((name, kwargs))
        return emit


class EmittingListenerTestCase(unittest.TestCase):
    def test_each_transition_is_scheduled_as_an_emit(self):
        emitter = FakeEmitter()
        listener = EmittingListener(emitter)

        async def scenario():
            listener.presence_changed(True)
            listener.pomodoro_started(25)
            listener.pomodoro_abandoned(10)
            listener.break_due(25)
            listener.break_started(5)
            listener.break_over()
            await listener.drain()

        asyncio.run(scenario())
        assert_that(emitter.emitted, equal_to([
            ('presence_changed', {'present': True}),
            ('pomodoro_started', {'duration_min': 25}),
            ('pomodoro_abandoned', {'minutes_worked': 10}),
            ('break_due', {'minutes_worked': 25}),
            ('break_started', {'break_min': 5}),
            ('break_over', {}),
        ]))

    def test_a_failing_emit_does_not_stop_the_others(self):
        class Flaky(FakeEmitter):
            async def break_due(self, **kwargs):
                raise RuntimeError('network down')

        emitter = Flaky()
        listener = EmittingListener(emitter)

        async def scenario():
            listener.break_due(25)
            listener.break_over()
            await listener.drain()

        asyncio.run(scenario())
        assert_that(emitter.emitted, equal_to([('break_over', {})]))


if __name__ == '__main__':
    unittest.main()
