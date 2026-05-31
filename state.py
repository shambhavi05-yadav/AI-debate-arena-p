from dataclasses import dataclass, field
from typing import List, Dict

@dataclass
class DebateState:
    topic: str
    current_round: int = 0
    max_rounds: int = 3

    # Full argument history: list of {"side": "FOR"/"AGAINST", "round": int, "argument": str}
    history: List[Dict] = field(default_factory=list)

    # Scores per round: list of {"round": int, "for_score": int, "against_score": int, "fallacies": list}
    scores: List[Dict] = field(default_factory=list)

    # Total running scores
    total_for: int = 0
    total_against: int = 0

    winner: str = None
    verdict: str = None

    def add_argument(self, side: str, argument: str):
        self.history.append({
            "side": side,
            "round": self.current_round,
            "argument": argument
        })

    def get_last_argument(self, side: str) -> str:
        """Get the most recent argument from a given side."""
        for entry in reversed(self.history):
            if entry["side"] == side:
                return entry["argument"]
        return None

    def get_opponent_last_argument(self, my_side: str) -> str:
        """Get the most recent argument from the opposing side."""
        opponent = "AGAINST" if my_side == "FOR" else "FOR"
        return self.get_last_argument(opponent)

    def add_round_scores(self, round_num: int, for_score: int, against_score: int, fallacies: list):
        self.scores.append({
            "round": round_num,
            "for_score": for_score,
            "against_score": against_score,
            "fallacies": fallacies
        })
        self.total_for += for_score
        self.total_against += against_score

    def is_debate_over(self) -> bool:
        return self.current_round >= self.max_rounds

    def get_full_debate_text(self) -> str:
        """Returns the entire debate as a readable string for the judge."""
        text = f"DEBATE TOPIC: {self.topic}\n\n"
        for entry in self.history:
            text += f"[Round {entry['round']} - {entry['side']} side]:\n{entry['argument']}\n\n"
        return text
