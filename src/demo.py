#!/usr/bin/env python3

from tdd_lazydoro.raspi.build import build
from tdd_lazydoro.printing_listener import PrintingListener

"""
Run fast for demo purposes
"""

runner = build(ticks_per_minute=5, speed=5, listener=PrintingListener())
runner.run()
