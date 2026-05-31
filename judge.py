from groq import Groq
import os
import json
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = "llama-3.3-70b-versatile"

JUDGE_SYSTEM_PROMPT = """You are JUDGE SOLOMON — a fair, impartial debate evaluator.
You evaluate arguments on three criteria:
1. Logic strength (1-10)
2. Evidence quality (1-10)
3. Persuasiveness (1-10)

You detect logical fallacies: Strawman, Ad hominem, False dichotomy, Slippery slope, Appeal to emotion, Hasty generalization.

You ALWAYS respond in valid JSON format only. No extra text. No markdown fences. Just raw JSON.
"""

def score_round(topic: str, for_argument: str, against_argument: str, round_num: int) -> dict:
    user_message = f"""Debate topic: "{topic}"
Round {round_num}

FOR side argument:
"{for_argument}"

AGAINST side argument:
"{against_argument}"

Respond ONLY with this JSON (no markdown, no extra text, just raw JSON):
{{
  "for_scores": {{"logic": 0, "evidence": 0, "persuasiveness": 0, "total": 0}},
  "against_scores": {{"logic": 0, "evidence": 0, "persuasiveness": 0, "total": 0}},
  "fallacies": [{{"side": "FOR or AGAINST", "fallacy": "name", "explanation": "reason"}}],
  "round_winner": "FOR or AGAINST",
  "round_comment": "one sentence explaining who won"
}}"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
            {"role": "user", "content": user_message}
        ],
        max_tokens=500
    )
    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "for_scores": {"logic": 5, "evidence": 5, "persuasiveness": 5, "total": 15},
            "against_scores": {"logic": 5, "evidence": 5, "persuasiveness": 5, "total": 15},
            "fallacies": [],
            "round_winner": "TIE",
            "round_comment": "Scores unavailable for this round."
        }


def get_final_verdict(full_debate_text: str, total_for: int, total_against: int) -> dict:
    user_message = f"""{full_debate_text}

FINAL SCORES:
FOR side total: {total_for}
AGAINST side total: {total_against}

Respond ONLY with this JSON (no markdown, no extra text, just raw JSON):
{{
  "winner": "FOR or AGAINST",
  "winning_debater": "ARIA or NEXUS",
  "verdict_summary": "2-3 sentence explanation",
  "best_argument": "Describe the strongest argument of the debate",
  "worst_fallacy": "The most glaring fallacy used, or None detected"
}}"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
            {"role": "user", "content": user_message}
        ],
        max_tokens=400
    )
    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        winner = "FOR" if total_for > total_against else "AGAINST"
        return {
            "winner": winner,
            "winning_debater": "ARIA" if winner == "FOR" else "NEXUS",
            "verdict_summary": f"The {winner} side wins with {max(total_for, total_against)} points.",
            "best_argument": "Unable to determine.",
            "worst_fallacy": "Unable to determine."
        }
