"""Reactive obstacle avoidance for the Gazebo demo."""
import math

STOP_DISTANCE = 0.55
CLEAR_DISTANCE = 0.70
FORWARD_SPEED = 0.25
TURN_SPEED = 0.65
MAX_TURN_TIME = 12.0  # simulation seconds, slightly longer than a full turn


class AvoidanceController:
    def __init__(self):
        self.turn = 0
        self.turn_started = None
        self.blocked = False

    def update(self, ranges, now):
        """Return linear speed, angular speed, front distance and robot state.

        Samples run from right (-90 degrees) to left (+90 degrees).
        Keep the turn direction until the front becomes clear; never reverse
        blindly because the simulated LiDAR only covers the front hemisphere.
        """
        if len(ranges) != 61 or any(not math.isfinite(r) or r <= 0 for r in ranges):
            return 0.0, 0.0, None, "Waiting for scan"

        front = min(ranges[22:39])
        if front >= CLEAR_DISTANCE:
            self.turn = 0
            self.turn_started = None
            self.blocked = False

        if self.blocked:
            return 0.0, 0.0, front, "Blocked - waiting for clearance"

        if self.turn or front < STOP_DISTANCE:
            if not self.turn:
                self.turn = 1 if sum(ranges[40:]) >= sum(ranges[:21]) else -1
                self.turn_started = now

            if now < self.turn_started:
                self.turn_started = now
            if now - self.turn_started >= MAX_TURN_TIME:
                self.turn = 0
                self.turn_started = None
                self.blocked = True
                return 0.0, 0.0, front, "Blocked - waiting for clearance"

            return 0.0, TURN_SPEED * self.turn, front, "Turning"

        return FORWARD_SPEED, 0.0, front, "Moving forward"
