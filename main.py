from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule
from rich.table import Table
from rich.prompt import Prompt, IntPrompt, Confirm
from rich.columns import Columns
from rich.text import Text
import datetime
import random

from state import DebateState
from debater import get_opening_argument, get_rebuttal
from judge import score_round, get_final_verdict
from analytics import compute_stats, generate_chart, get_confidence_label, get_rating

console = Console()

SURPRISE_TOPICS = [
    "Pineapple belongs on pizza",
    "Cats are better than dogs",
    "Social media does more harm than good",
    "AI will replace all programmers",
    "Online classes are better than offline classes",
    "Money can buy happiness",
    "Homework should be banned",
    "Video games are a waste of time",
    "Space exploration is worth the cost",
    "Remote work is better than office work",
    "Cryptocurrency is the future of money",
    "Zoos should be abolished",
    "Fast food is ruining society",
    "Electric vehicles will replace all petrol cars by 2040",
]


def print_argument(side: str, argument: str, round_num: int):
    if side == "FOR":
        title = f"🟣 ARIA (FOR) — Round {round_num}"
        border = "purple"
    else:
        title = f"🟠 NEXUS (AGAINST) — Round {round_num}"
        border = "dark_orange"
    console.print(Panel(argument, title=title, title_align="left", border_style=border))
    console.print()


def print_confidence(for_score: int, against_score: int):
    """Show confidence meters for both debaters."""
    console.print(f"  [bold purple]ARIA confidence   :[/bold purple] {get_confidence_label(for_score)}")
    console.print(f"  [bold dark_orange]NEXUS confidence  :[/bold dark_orange] {get_confidence_label(against_score)}")
    console.print()


def get_user_score(side: str) -> int:
    color = "purple" if side == "FOR" else "dark_orange"
    name = "ARIA" if side == "FOR" else "NEXUS"
    while True:
        try:
            score = IntPrompt.ask(f"  [bold {color}]Your score for {name}[/bold {color}] (1-10)")
            if 1 <= score <= 10:
                return score
            console.print("  [red]Enter a number between 1 and 10[/red]")
        except Exception:
            console.print("  [red]Invalid input[/red]")


def print_scores(result: dict, round_num: int, user_for=None, user_against=None):
    table = Table(title=f"⚖️  Round {round_num} Scores", show_header=True, header_style="bold cyan")
    table.add_column("Criteria", style="dim")
    table.add_column("ARIA (FOR)", justify="center", style="purple")
    table.add_column("NEXUS (AGAINST)", justify="center", style="dark_orange")

    fs = result["for_scores"]
    as_ = result["against_scores"]

    table.add_row("Logic",          str(fs["logic"]),          str(as_["logic"]))
    table.add_row("Evidence",       str(fs["evidence"]),       str(as_["evidence"]))
    table.add_row("Persuasiveness", str(fs["persuasiveness"]), str(as_["persuasiveness"]))

    if user_for and user_against:
        table.add_row("[bold yellow]Your Score[/bold yellow]",
                      f"[bold yellow]{user_for}[/bold yellow]",
                      f"[bold yellow]{user_against}[/bold yellow]")

    table.add_row("[bold]AI Judge Total[/bold]",
                  f"[bold]{fs['total']}[/bold]",
                  f"[bold]{as_['total']}[/bold]")

    console.print(table)

    if result["fallacies"]:
        console.print("\n[bold yellow]⚠️  Fallacies detected:[/bold yellow]")
        for f in result["fallacies"]:
            console.print(f"  • [{f['side']}] [yellow]{f['fallacy']}[/yellow]: {f['explanation']}")

    winner_color = "purple" if result["round_winner"] == "FOR" else "dark_orange"
    console.print(f"\n[bold {winner_color}]Round {round_num} winner: {result['round_winner']} side[/bold {winner_color}]")
    console.print(f"[dim]{result['round_comment']}[/dim]\n")


def print_stats_panel(stats: dict):
    """Print the detailed stats panel."""
    console.print(Rule("[bold cyan]📊 DEBATE STATISTICS[/bold cyan]", style="cyan"))
    console.print()

    # Criteria comparison
    table = Table(title="Criteria Breakdown", show_header=True, header_style="bold white")
    table.add_column("Criteria", style="dim")
    table.add_column("ARIA (FOR)", justify="center", style="purple")
    table.add_column("NEXUS (AGAINST)", justify="center", style="dark_orange")
    table.add_column("Winner", justify="center")

    def winner_cell(a, b, a_name="ARIA", b_name="NEXUS"):
        if a > b:   return f"[purple]{a_name}[/purple]"
        elif b > a: return f"[dark_orange]{b_name}[/dark_orange]"
        else:       return "[dim]TIE[/dim]"

    table.add_row("Logic",      str(stats["for_logic"]),      str(stats["against_logic"]),
                  winner_cell(stats["for_logic"], stats["against_logic"]))
    table.add_row("Evidence",   str(stats["for_evidence"]),   str(stats["against_evidence"]),
                  winner_cell(stats["for_evidence"], stats["against_evidence"]))
    table.add_row("Persuasion", str(stats["for_persuasion"]), str(stats["against_persuasion"]),
                  winner_cell(stats["for_persuasion"], stats["against_persuasion"]))
    table.add_row("Fallacies committed", str(stats["for_fallacies"]), str(stats["against_fallacies"]),
                  winner_cell(stats["against_fallacies"], stats["for_fallacies"], "ARIA (fewer)", "NEXUS (fewer)"))
    table.add_row("Rounds won", str(stats["for_wins"]), str(stats["against_wins"]),
                  winner_cell(stats["for_wins"], stats["against_wins"]))

    console.print(table)
    console.print()

    # Ratings
    for_rating, for_emoji   = stats["for_rating"]
    ag_rating,  ag_emoji    = stats["against_rating"]

    console.print(f"  [bold purple]🟣 ARIA rating    :[/bold purple] {for_emoji} [bold]{for_rating}[/bold]  (avg {stats['for_avg']:.1f} pts/round)")
    console.print(f"  [bold dark_orange]🟠 NEXUS rating   :[/bold dark_orange] {ag_emoji} [bold]{ag_rating}[/bold]  (avg {stats['against_avg']:.1f} pts/round)")
    console.print()


def print_final_verdict(verdict: dict, state: DebateState, user_for: int, user_against: int):
    console.print(Rule("[bold yellow]⚖️  FINAL VERDICT[/bold yellow]", style="yellow"))
    console.print()

    table = Table(title="📊 Final Score Summary", show_header=True, header_style="bold white")
    table.add_column("", style="dim")
    table.add_column("ARIA (FOR)", justify="center", style="purple")
    table.add_column("NEXUS (AGAINST)", justify="center", style="dark_orange")
    table.add_row("AI Judge Score", str(state.total_for), str(state.total_against))
    if user_for or user_against:
        table.add_row("Your Score", str(user_for), str(user_against))
        table.add_row("[bold]Combined Total[/bold]",
                      f"[bold]{state.total_for + user_for}[/bold]",
                      f"[bold]{state.total_against + user_against}[/bold]")
    console.print(table)
    console.print()

    winner_side = verdict["winner"]
    winner_name = verdict["winning_debater"]
    color = "purple" if winner_side == "FOR" else "dark_orange"

    console.print(Panel(
        f"[bold {color}]🏆 WINNER: {winner_name} ({winner_side} side)[/bold {color}]\n\n"
        f"{verdict['verdict_summary']}",
        title="[bold yellow]AI JUDGE RESULT[/bold yellow]",
        border_style="yellow"
    ))
    console.print(f"\n[bold cyan]💡 Best argument:[/bold cyan]")
    console.print(f"[italic]{verdict['best_argument']}[/italic]\n")
    console.print(f"[bold red]🚩 Worst fallacy:[/bold red]")
    console.print(f"[italic]{verdict['worst_fallacy']}[/italic]\n")


def save_debate(state, verdict, topic, max_rounds, user_for, user_against, stats):
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"debate_{timestamp}.txt"
    lines = []
    lines.append("=" * 70)
    lines.append("AI DEBATE ARENA — DEBATE TRANSCRIPT")
    lines.append("=" * 70)
    lines.append(f"Topic   : {topic}")
    lines.append(f"Date    : {datetime.datetime.now().strftime('%B %d, %Y %I:%M %p')}")
    lines.append(f"Rounds  : {max_rounds}")
    lines.append("")
    for entry in state.history:
        name = "ARIA (FOR)" if entry["side"] == "FOR" else "NEXUS (AGAINST)"
        lines.append("-" * 70)
        lines.append(f"[Round {entry['round']}] {name}:")
        lines.append(entry["argument"])
        lines.append("")
    lines.append("=" * 70)
    lines.append("SCORES")
    lines.append("=" * 70)
    for s in state.scores:
        lines.append(f"Round {s['round']}: FOR={s['for_score']}  AGAINST={s['against_score']}")
    lines.append(f"\nAI Judge Total — ARIA: {state.total_for}  |  NEXUS: {state.total_against}")
    lines.append(f"Your Score     — ARIA: {user_for}  |  NEXUS: {user_against}")
    lines.append("")
    lines.append("=" * 70)
    lines.append("STATS")
    lines.append("=" * 70)
    fr, fe = stats["for_rating"]
    ar, ae = stats["against_rating"]
    lines.append(f"ARIA  rating : {fe} {fr}  (avg {stats['for_avg']:.1f}/round)")
    lines.append(f"NEXUS rating : {ae} {ar}  (avg {stats['against_avg']:.1f}/round)")
    lines.append(f"ARIA  fallacies : {stats['for_fallacies']}")
    lines.append(f"NEXUS fallacies : {stats['against_fallacies']}")
    lines.append("")
    lines.append("=" * 70)
    lines.append("FINAL VERDICT")
    lines.append("=" * 70)
    lines.append(f"Winner        : {verdict['winning_debater']} ({verdict['winner']} side)")
    lines.append(f"Summary       : {verdict['verdict_summary']}")
    lines.append(f"Best Argument : {verdict['best_argument']}")
    lines.append(f"Worst Fallacy : {verdict['worst_fallacy']}")
    lines.append("=" * 70)
    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return filename


# ─────────────────────────────────────────────
# MAIN DEBATE RUNNER
# ─────────────────────────────────────────────

def run_debate(topic: str, max_rounds: int, user_scoring: bool):
    state = DebateState(topic=topic, max_rounds=max_rounds)
    user_total_for = 0
    user_total_against = 0
    raw_scores = []   # store full judge dicts for analytics

    console.print()
    console.print(Rule("[bold white]AI DEBATE ARENA[/bold white]", style="white"))
    console.print(Panel(f"[bold white]{topic}[/bold white]",
                        title="📢 Today's Topic", border_style="bright_white"))
    console.print()

    for round_num in range(1, max_rounds + 1):
        state.current_round = round_num
        label = "Opening Arguments" if round_num == 1 else "Rebuttals"
        console.print(Rule(f"[cyan]ROUND {round_num} — {label}[/cyan]", style="cyan"))
        console.print()

        # FOR argument
        console.print("[dim]ARIA is preparing argument...[/dim]")
        if round_num == 1:
            for_arg = get_opening_argument(topic, "FOR")
        else:
            for_arg = get_rebuttal(topic, "FOR", state.get_last_argument("AGAINST"), round_num)
        state.add_argument("FOR", for_arg)
        print_argument("FOR", for_arg, round_num)

        user_for = 0
        if user_scoring:
            user_for = get_user_score("FOR")

        # AGAINST argument
        console.print("[dim]NEXUS is preparing argument...[/dim]")
        if round_num == 1:
            against_arg = get_opening_argument(topic, "AGAINST")
        else:
            against_arg = get_rebuttal(topic, "AGAINST", state.get_last_argument("FOR"), round_num)
        state.add_argument("AGAINST", against_arg)
        print_argument("AGAINST", against_arg, round_num)

        user_against = 0
        if user_scoring:
            user_against = get_user_score("AGAINST")
            user_total_for += user_for
            user_total_against += user_against

        # Judge scoring
        console.print(f"[dim]Judge is scoring round {round_num}...[/dim]")
        result = score_round(topic, for_arg, against_arg, round_num)
        raw_scores.append(result)
        print_scores(result, round_num,
                     user_for if user_scoring else None,
                     user_against if user_scoring else None)
        state.add_round_scores(round_num, result["for_scores"]["total"],
                               result["against_scores"]["total"], result["fallacies"])

        # Confidence meters after each round
        console.print("[bold white]📊 Current confidence levels:[/bold white]")
        print_confidence(state.total_for, state.total_against)

    # Final verdict
    console.print("[dim]Judge is deliberating final verdict...[/dim]\n")
    verdict = get_final_verdict(state.get_full_debate_text(), state.total_for, state.total_against)
    state.winner = verdict["winner"]
    state.verdict = verdict["verdict_summary"]

    print_final_verdict(verdict, state, user_total_for, user_total_against)

    # Stats panel
    stats = compute_stats(state, raw_scores)
    print_stats_panel(stats)

    return state, verdict, raw_scores, stats, user_total_for, user_total_against


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    console.print()
    console.print(Panel(
        "[bold cyan]Welcome to the AI Debate Arena! 🎤[/bold cyan]\n"
        "[dim]Watch two AIs argue any topic — then judge them yourself![/dim]",
        border_style="cyan"
    ))
    console.print()

    while True:
        console.print("[bold white]Choose your topic:[/bold white]")
        console.print("  [cyan]1.[/cyan] Enter your own topic")
        console.print("  [cyan]2.[/cyan] 🎲 Surprise me!")
        console.print("  [cyan]3.[/cyan] Exit")
        console.print()

        choice = Prompt.ask("Your choice", choices=["1", "2", "3"], default="1")

        if choice == "3":
            console.print("\n[bold cyan]Thanks for using AI Debate Arena! Goodbye! 👋[/bold cyan]\n")
            break

        if choice == "2":
            topic = random.choice(SURPRISE_TOPICS)
            console.print(f"\n[bold yellow]🎲 Random topic: {topic}[/bold yellow]\n")
        else:
            topic = Prompt.ask("\n[bold]Enter debate topic[/bold]").strip()
            if not topic:
                topic = "Social media does more harm than good"

        console.print("\n[bold white]How many rounds?[/bold white]")
        console.print("  [cyan]1.[/cyan] 3 rounds (quick)")
        console.print("  [cyan]2.[/cyan] 5 rounds (standard)")
        console.print("  [cyan]3.[/cyan] 7 rounds (intense)")
        round_choice = Prompt.ask("Your choice", choices=["1", "2", "3"], default="1")
        max_rounds = {"1": 3, "2": 5, "3": 7}[round_choice]

        user_scoring = Confirm.ask("\n[bold white]Score each argument yourself?[/bold white]", default=True)

        state, verdict, raw_scores, stats, user_for, user_against = run_debate(
            topic, max_rounds, user_scoring
        )

        # Save transcript
        console.print()
        if Confirm.ask("[bold white]Save debate transcript?[/bold white]", default=True):
            fname = save_debate(state, verdict, topic, max_rounds, user_for, user_against, stats)
            console.print(f"[bold green]✅ Transcript saved: {fname}[/bold green]")

        # Generate chart
        if Confirm.ask("[bold white]Generate performance chart (PNG)?[/bold white]", default=True):
            console.print("[dim]Generating chart...[/dim]")
            try:
                chart_file = generate_chart(state, raw_scores, topic)
                console.print(f"[bold green]✅ Chart saved: {chart_file}[/bold green]")
                console.print(f"[dim]Open the PNG file to see the visual analysis![/dim]")
            except Exception as e:
                console.print(f"[red]Chart generation failed: {e}[/red]")
                console.print("[dim]Run: pip install matplotlib numpy[/dim]")

        console.print()
        if not Confirm.ask("[bold white]Start a new debate?[/bold white]", default=True):
            console.print("\n[bold cyan]Thanks for using AI Debate Arena! Goodbye! 👋[/bold cyan]\n")
            break
        console.print()
