from dataclasses import asdict, dataclass


# @dataclass automatically generates __init__, __repr__, and __eq__.
# frozen=True makes this object read-only so game rules cannot be changed by mistake.
@dataclass(frozen=True)
class GameConfig:
    """
    Centralized rule settings for a game session.

    Shared by both Single-Player and Multiplayer modes so scoring
    and round limits stay consistent everywhere.
    """

    target_count: int = 100            # Only ranks 1..100 award points
    total_rounds: int = 5              # Total rounds in one session
    guesses_per_round: int = 1         # 1 guess (or skip "") per round
    guess_duration_seconds: int = 60   # 1-minute countdown per guess

    def to_dict(self) -> dict:
        """
        Convert this config object into a plain dictionary.
        """
        return asdict(self)


# Ready-to-use default instance imported by the game engine
DEFAULT_GAME_CONFIG = GameConfig()