# environment.py
import random

class Environment:
    def __init__(self):
        self.coins = 0
        self.village_level = 1
        self.last_event = None
        self.last_gain = 0

    def roll_dice(self):
        outcome = random.choices(
            ["coins", "attack", "steal", "raid"],
            weights=[0.4, 0.2, 0.2, 0.2]
        )[0]

        base_gain = {
            "coins": 50,
            "attack": 30,
            "steal": 40,
            "raid": 60
        }[outcome]

        # 🔥 reward cresce col livello
        gain = base_gain * self.village_level

        self.coins += gain
        self.last_event = outcome
        self.last_gain = gain

    def upgrade(self):
        cost = self.village_level * 200
        if self.coins >= cost:
            self.coins -= cost
            self.village_level += 1

    def observe(self):
        return {
            "coins": self.coins,
            "village_level": self.village_level
        }
