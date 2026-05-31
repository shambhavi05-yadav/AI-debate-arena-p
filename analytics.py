import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from state import DebateState
import datetime

# ─────────────────────────────────────────────
# RATING SYSTEM
# ─────────────────────────────────────────────

def get_rating(avg_score: float) -> tuple:
    """Return (rating_label, emoji) based on average score per round."""
    if avg_score >= 27:
        return "GRANDMASTER", "👑"
    elif avg_score >= 24:
        return "MASTER", "🏆"
    elif avg_score >= 21:
        return "EXPERT", "⭐"
    elif avg_score >= 18:
        return "ADVANCED", "🔥"
    elif avg_score >= 15:
        return "INTERMEDIATE", "💪"
    else:
        return "BEGINNER", "🌱"


def get_confidence_label(score: int) -> str:
    """Convert a score to a confidence percentage."""
    confidence = int((score / 30) * 100)
    if confidence >= 85:
        bar = "████████████ VERY HIGH"
    elif confidence >= 70:
        bar = "█████████░░░ HIGH"
    elif confidence >= 55:
        bar = "███████░░░░░ MODERATE"
    elif confidence >= 40:
        bar = "█████░░░░░░░ LOW"
    else:
        bar = "███░░░░░░░░░ VERY LOW"
    return f"{confidence}%  {bar}"


# ─────────────────────────────────────────────
# STATS PANEL
# ─────────────────────────────────────────────

def compute_stats(state: DebateState, raw_scores: list) -> dict:
    """
    Compute detailed stats from the debate.
    raw_scores: list of dicts from judge (for_scores, against_scores, fallacies)
    """
    rounds = len(raw_scores)

    # Per-criteria totals
    for_logic = sum(r["for_scores"]["logic"] for r in raw_scores)
    for_evidence = sum(r["for_scores"]["evidence"] for r in raw_scores)
    for_persuasion = sum(r["for_scores"]["persuasiveness"] for r in raw_scores)

    against_logic = sum(r["against_scores"]["logic"] for r in raw_scores)
    against_evidence = sum(r["against_scores"]["evidence"] for r in raw_scores)
    against_persuasion = sum(r["against_scores"]["persuasiveness"] for r in raw_scores)

    # Fallacies
    for_fallacies = sum(1 for r in raw_scores for f in r["fallacies"] if f["side"] == "FOR")
    against_fallacies = sum(1 for r in raw_scores for f in r["fallacies"] if f["side"] == "AGAINST")

    # Round wins
    for_wins = sum(1 for s in state.scores if s["for_score"] > s["against_score"])
    against_wins = sum(1 for s in state.scores if s["against_score"] > s["for_score"])
    ties = rounds - for_wins - against_wins

    # Averages
    for_avg = state.total_for / rounds if rounds > 0 else 0
    against_avg = state.total_against / rounds if rounds > 0 else 0

    return {
        "rounds": rounds,
        "for_logic": for_logic, "against_logic": against_logic,
        "for_evidence": for_evidence, "against_evidence": against_evidence,
        "for_persuasion": for_persuasion, "against_persuasion": against_persuasion,
        "for_fallacies": for_fallacies, "against_fallacies": against_fallacies,
        "for_wins": for_wins, "against_wins": against_wins, "ties": ties,
        "for_avg": for_avg, "against_avg": against_avg,
        "for_rating": get_rating(for_avg),
        "against_rating": get_rating(against_avg),
    }


# ─────────────────────────────────────────────
# CHART GENERATOR
# ─────────────────────────────────────────────

def generate_chart(state: DebateState, raw_scores: list, topic: str) -> str:
    """Generate a performance chart and save as PNG. Returns filename."""

    rounds = list(range(1, len(raw_scores) + 1))
    for_totals = [r["for_scores"]["total"] for r in raw_scores]
    against_totals = [r["against_scores"]["total"] for r in raw_scores]

    for_logic     = [r["for_scores"]["logic"] for r in raw_scores]
    against_logic = [r["against_scores"]["logic"] for r in raw_scores]
    for_evidence     = [r["for_scores"]["evidence"] for r in raw_scores]
    against_evidence = [r["against_scores"]["evidence"] for r in raw_scores]
    for_persuasion     = [r["for_scores"]["persuasiveness"] for r in raw_scores]
    against_persuasion = [r["against_scores"]["persuasiveness"] for r in raw_scores]

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.patch.set_facecolor('#1a1a2e')

    PURPLE = '#9b59b6'
    ORANGE = '#e67e22'
    BG     = '#1a1a2e'
    PANEL  = '#16213e'
    WHITE  = '#ecf0f1'
    GRID   = '#2c3e50'

    for ax in axes.flat:
        ax.set_facecolor(PANEL)
        ax.tick_params(colors=WHITE, labelsize=9)
        ax.xaxis.label.set_color(WHITE)
        ax.yaxis.label.set_color(WHITE)
        ax.title.set_color(WHITE)
        for spine in ax.spines.values():
            spine.set_edgecolor(GRID)

    x = np.arange(len(rounds))
    width = 0.35

    # ── Chart 1: Total scores per round ──
    ax1 = axes[0, 0]
    bars1 = ax1.bar(x - width/2, for_totals,     width, label='ARIA (FOR)',     color=PURPLE, alpha=0.85)
    bars2 = ax1.bar(x + width/2, against_totals, width, label='NEXUS (AGAINST)',color=ORANGE, alpha=0.85)
    ax1.set_title('Total Score Per Round', fontweight='bold', pad=10)
    ax1.set_xticks(x)
    ax1.set_xticklabels([f'R{r}' for r in rounds])
    ax1.set_ylabel('Score')
    ax1.set_ylim(0, 32)
    ax1.legend(facecolor=PANEL, labelcolor=WHITE, fontsize=8)
    ax1.yaxis.grid(True, color=GRID, linestyle='--', alpha=0.5)
    ax1.set_axisbelow(True)
    for bar in bars1:
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                 str(int(bar.get_height())), ha='center', va='bottom', color=WHITE, fontsize=8)
    for bar in bars2:
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                 str(int(bar.get_height())), ha='center', va='bottom', color=WHITE, fontsize=8)

    # ── Chart 2: Running cumulative score ──
    ax2 = axes[0, 1]
    cumfor     = np.cumsum(for_totals)
    cumagainst = np.cumsum(against_totals)
    ax2.plot(rounds, cumfor,     'o-', color=PURPLE, linewidth=2.5, markersize=7, label='ARIA (FOR)')
    ax2.plot(rounds, cumagainst, 's-', color=ORANGE, linewidth=2.5, markersize=7, label='NEXUS (AGAINST)')
    ax2.fill_between(rounds, cumfor, cumagainst,
                     where=[f > a for f, a in zip(cumfor, cumagainst)],
                     alpha=0.15, color=PURPLE)
    ax2.fill_between(rounds, cumfor, cumagainst,
                     where=[a >= f for f, a in zip(cumfor, cumagainst)],
                     alpha=0.15, color=ORANGE)
    ax2.set_title('Cumulative Score', fontweight='bold', pad=10)
    ax2.set_xlabel('Round')
    ax2.set_ylabel('Total Points')
    ax2.legend(facecolor=PANEL, labelcolor=WHITE, fontsize=8)
    ax2.yaxis.grid(True, color=GRID, linestyle='--', alpha=0.5)
    ax2.set_axisbelow(True)
    ax2.set_xticks(rounds)

    # ── Chart 3: Criteria breakdown ──
    ax3 = axes[1, 0]
    criteria = ['Logic', 'Evidence', 'Persuasion']
    for_vals     = [sum(for_logic), sum(for_evidence), sum(for_persuasion)]
    against_vals = [sum(against_logic), sum(against_evidence), sum(against_persuasion)]
    cx = np.arange(len(criteria))
    ax3.bar(cx - width/2, for_vals,     width, color=PURPLE, alpha=0.85, label='ARIA (FOR)')
    ax3.bar(cx + width/2, against_vals, width, color=ORANGE, alpha=0.85, label='NEXUS (AGAINST)')
    ax3.set_title('Criteria Breakdown (All Rounds)', fontweight='bold', pad=10)
    ax3.set_xticks(cx)
    ax3.set_xticklabels(criteria)
    ax3.set_ylabel('Total Score')
    ax3.legend(facecolor=PANEL, labelcolor=WHITE, fontsize=8)
    ax3.yaxis.grid(True, color=GRID, linestyle='--', alpha=0.5)
    ax3.set_axisbelow(True)

    # ── Chart 4: Radar / spider-like summary ──
    ax4 = axes[1, 1]
    ax4.set_xlim(0, 10)
    ax4.set_ylim(0, 6)
    ax4.axis('off')

    total_rounds = len(rounds)
    for_avg     = sum(for_totals) / total_rounds
    against_avg = sum(against_totals) / total_rounds
    for_rating, for_emoji   = get_rating(for_avg)
    ag_rating,  ag_emoji    = get_rating(against_avg)

    summary_lines = [
        ("DEBATE SUMMARY", None, WHITE, 13, 'bold'),
        ("", None, WHITE, 10, 'normal'),
        (f"🟣 ARIA (FOR)", None, PURPLE, 11, 'bold'),
        (f"  Avg score/round : {for_avg:.1f}", None, WHITE, 9, 'normal'),
        (f"  Rating          : {for_emoji} {for_rating}", None, WHITE, 9, 'normal'),
        (f"  Rounds won      : {state.scores and sum(1 for s in state.scores if s['for_score'] > s['against_score'])}", None, WHITE, 9, 'normal'),
        ("", None, WHITE, 10, 'normal'),
        (f"🟠 NEXUS (AGAINST)", None, ORANGE, 11, 'bold'),
        (f"  Avg score/round : {against_avg:.1f}", None, WHITE, 9, 'normal'),
        (f"  Rating          : {ag_emoji} {ag_rating}", None, WHITE, 9, 'normal'),
        (f"  Rounds won      : {state.scores and sum(1 for s in state.scores if s['against_score'] > s['for_score'])}", None, WHITE, 9, 'normal'),
        ("", None, WHITE, 10, 'normal'),
        (f"🏆 WINNER: {'ARIA' if sum(for_totals) > sum(against_totals) else 'NEXUS'}",
         None, PURPLE if sum(for_totals) > sum(against_totals) else ORANGE, 12, 'bold'),
    ]

    y_pos = 5.5
    for line, _, color, size, weight in summary_lines:
        ax4.text(0.3, y_pos, line, color=color, fontsize=size, fontweight=weight, va='top')
        y_pos -= 0.42

    # Title
    short_topic = topic if len(topic) <= 50 else topic[:47] + "..."
    fig.suptitle(f'AI Debate Arena — "{short_topic}"',
                 color=WHITE, fontsize=13, fontweight='bold', y=0.98)

    plt.tight_layout(rect=[0, 0, 1, 0.96])

    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"debate_chart_{timestamp}.png"
    plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor=BG)
    plt.close()

    return filename
