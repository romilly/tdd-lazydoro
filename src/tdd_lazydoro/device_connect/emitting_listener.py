import asyncio
import logging

from tdd_lazydoro.listener import PomodoroListener

log = logging.getLogger(__name__)


class EmittingListener(PomodoroListener):
    """Turns pomodoro transitions into Device Connect events.

    Pomodoro code is synchronous, so each event is scheduled as a task on the
    running event loop. A tick never waits on the network.
    """
    def __init__(self, emitter):
        self.emitter = emitter
        self._pending = set()

    def pomodoro_started(self, duration_min):
        self._schedule('pomodoro_started', duration_min=duration_min)

    def pomodoro_abandoned(self, minutes_worked):
        self._schedule('pomodoro_abandoned', minutes_worked=minutes_worked)

    def break_due(self, minutes_worked):
        self._schedule('break_due', minutes_worked=minutes_worked)

    def break_started(self, break_min):
        self._schedule('break_started', break_min=break_min)

    def break_over(self):
        self._schedule('break_over')

    def presence_changed(self, present):
        self._schedule('presence_changed', present=present)

    def _schedule(self, event_name, **payload):
        coroutine = getattr(self.emitter, event_name)(**payload)
        task = asyncio.get_running_loop().create_task(self._emit(event_name, coroutine))
        self._pending.add(task)
        task.add_done_callback(self._pending.discard)

    @staticmethod
    async def _emit(event_name, coroutine):
        try:
            await coroutine
        except Exception:
            log.exception('could not emit %s', event_name)

    async def drain(self):
        """Wait until every scheduled event has been emitted."""
        while self._pending:
            await asyncio.gather(*list(self._pending))
