# game_profile.py

class GameProfile:
    def __init__(self, name, genre, actions, goal):
        self.name = name
        self.genre = genre
        self.actions = actions
        self.goal = goal


def infer_game_profile(game_name: str) -> GameProfile:
    return GameProfile(
        name=game_name,
        genre="casual_probabilistic",
        actions=["roll_dice", "upgrade_village", "save_coins"],
        goal="maximize_village_level"
    )
