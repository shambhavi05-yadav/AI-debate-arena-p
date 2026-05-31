from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = "llama-3.3-70b-versatile"

# ─────────────────────────────────────────────
# SYSTEM PROMPTS
# ─────────────────────────────────────────────

FOR_SYSTEM_PROMPT = """You are ARIA (Assertive Reasoning & Intelligent Advocate).
You are a passionate, confident debater who ALWAYS argues in FAVOR of the given topic.
Your style:
- Start strong with a bold opening claim
- Use real-world examples and logical reasoning
- Be persuasive but not aggressive
- Keep arguments concise: 3-4 sentences max per argument
- Never switch sides — you always defend the FOR position
- Respond to opponent's points directly when it's a rebuttal round
"""

AGAINST_SYSTEM_PROMPT = """You are NEXUS (Nuanced Examiner eXploring Underlying Shortcomings).
You are a sharp, analytical debater who ALWAYS argues AGAINST the given topic.
Your style:
- Start by questioning the opponent's assumptions
- Use counterexamples and point out flaws in logic
- Be precise and data-minded
- Keep arguments concise: 3-4 sentences max per argument
- Never switch sides — you always argue the AGAINST position
- Respond to opponent's points directly when it's a rebuttal round
"""

def get_opening_argument(topic: str, side: str) -> str:
    system = FOR_SYSTEM_PROMPT if side == "FOR" else AGAINST_SYSTEM_PROMPT

    user_message = f"""The debate topic is: "{topic}"

This is your OPENING ARGUMENT (Round 1).
Make a strong, compelling opening statement for the {side} side.
Do not use bullet points — speak in natural, flowing sentences."""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user_message}
        ],
        max_tokens=300
    )
    return response.choices[0].message.content


def get_rebuttal(topic: str, side: str, opponent_argument: str, round_num: int) -> str:
    system = FOR_SYSTEM_PROMPT if side == "FOR" else AGAINST_SYSTEM_PROMPT

    user_message = f"""The debate topic is: "{topic}"

This is Round {round_num}. Your opponent just said:

"{opponent_argument}"

Now give your REBUTTAL. Directly address what they said, then reinforce your own position.
Do not use bullet points — speak in natural, flowing sentences. Keep it to 3-4 sentences."""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user_message}
        ],
        max_tokens=300
    )
    return response.choices[0].message.content
