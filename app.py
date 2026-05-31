import streamlit as st
import random
import datetime
import matplotlib
matplotlib.use('Agg')
import os
from dotenv import load_dotenv

from state import DebateState
from debater import get_opening_argument, get_rebuttal
from judge import score_round, get_final_verdict
from analytics import compute_stats, get_rating, generate_chart

load_dotenv()

st.set_page_config(page_title="AI Debate Arena", page_icon="🎤", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;900&display=swap');

* { font-family: 'Inter', sans-serif; }
.stApp { background: #080818; color: #e8eaf6; }
#MainMenu, footer, header { visibility: hidden; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0f0f1f; }
::-webkit-scrollbar-thumb { background: #9b59b6; border-radius: 3px; }

/* ── Hero section ── */
.hero-wrap {
    background: linear-gradient(160deg, #0d0d2b 0%, #1a0a2e 50%, #0d1a2e 100%);
    border: 1px solid rgba(155,89,182,0.3);
    border-radius: 20px;
    padding: 2.5rem 2rem 2rem;
    text-align: center;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.hero-wrap::before {
    content: '';
    position: absolute; top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(ellipse at center, rgba(155,89,182,0.08) 0%, transparent 60%);
    pointer-events: none;
}
.hero-title {
    font-size: 3.2rem; font-weight: 900; margin: 0;
    background: linear-gradient(135deg, #c39bd3 0%, #9b59b6 40%, #e67e22 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    text-shadow: none; letter-spacing: -0.02em;
}
.hero-sub {
    color: #8892b0; font-size: 1.05rem; margin-top: 0.5rem; letter-spacing: 0.02em;
}
.vs-badge {
    display: inline-flex; align-items: center; gap: 1rem;
    background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08);
    border-radius: 50px; padding: 0.5rem 1.5rem; margin-top: 1.2rem;
    font-size: 0.9rem; color: #8892b0;
}
.vs-for { color: #c39bd3; font-weight: 700; }
.vs-against { color: #f0a500; font-weight: 700; }
.vs-dot { color: #636e72; font-size: 1.2rem; }

/* ── Topic input ── */
.stTextInput > div > div > input {
    background: #0f0f2e !important;
    border: 2px solid rgba(155,89,182,0.4) !important;
    border-radius: 12px !important;
    color: #e8eaf6 !important;
    font-size: 1rem !important;
    padding: 0.8rem 1.2rem !important;
    transition: border-color 0.2s;
}
.stTextInput > div > div > input:focus {
    border-color: #9b59b6 !important;
    box-shadow: 0 0 0 3px rgba(155,89,182,0.15) !important;
}

/* ── Selectbox ── */
.stSelectbox > div > div {
    background: #0f0f2e !important;
    border: 2px solid rgba(155,89,182,0.3) !important;
    border-radius: 12px !important;
    color: #e8eaf6 !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #7d3c98, #9b59b6) !important;
    color: white !important; border: none !important;
    border-radius: 10px !important; font-weight: 700 !important;
    font-size: 0.9rem !important; padding: 0.6rem 1.2rem !important;
    transition: all 0.2s !important;
    box-shadow: 0 4px 15px rgba(155,89,182,0.3) !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(155,89,182,0.5) !important;
    background: linear-gradient(135deg, #9b59b6, #c39bd3) !important;
}
[data-testid="baseButton-primary"] > button,
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #c0392b, #e74c3c) !important;
    box-shadow: 0 4px 15px rgba(231,76,60,0.4) !important;
    font-size: 1.1rem !important; padding: 0.8rem 2rem !important;
}

/* ── Topic pill buttons ── */
.topic-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 0.6rem; margin-top: 0.8rem; }
.topic-pill {
    background: rgba(155,89,182,0.08);
    border: 1px solid rgba(155,89,182,0.25);
    border-radius: 50px; padding: 0.5rem 1rem;
    color: #c39bd3; font-size: 0.85rem; text-align: center;
    cursor: pointer; transition: all 0.2s;
}
.topic-pill:hover { background: rgba(155,89,182,0.2); border-color: #9b59b6; }

/* ── Section labels ── */
.section-label {
    font-size: 0.75rem; font-weight: 700; letter-spacing: 0.12em;
    text-transform: uppercase; color: #636e72; margin-bottom: 0.5rem;
}

/* ── Setup card ── */
.setup-card {
    background: linear-gradient(145deg, #0d0d2b, #120d2e);
    border: 1px solid rgba(155,89,182,0.2);
    border-radius: 16px; padding: 1.5rem; height: 100%;
}

/* ── Argument cards ── */
.for-card {
    background: linear-gradient(135deg, #130a20, #1e1040);
    border: 1px solid rgba(155,89,182,0.35);
    border-left: 4px solid #9b59b6;
    border-radius: 14px; padding: 1.3rem 1.6rem;
    margin: 0.8rem 0;
    box-shadow: 0 4px 20px rgba(155,89,182,0.15);
    transition: box-shadow 0.2s;
}
.against-card {
    background: linear-gradient(135deg, #1a0f00, #2a1800);
    border: 1px solid rgba(230,126,34,0.35);
    border-left: 4px solid #e67e22;
    border-radius: 14px; padding: 1.3rem 1.6rem;
    margin: 0.8rem 0;
    box-shadow: 0 4px 20px rgba(230,126,34,0.15);
}
.card-header {
    font-size: 0.78rem; font-weight: 800; letter-spacing: 0.1em;
    margin-bottom: 0.7rem; text-transform: uppercase; display: flex;
    align-items: center; gap: 0.4rem;
}
.for-header { color: #c39bd3; }
.against-header { color: #f5a623; }
.card-text { color: #ccd6f6; line-height: 1.75; font-size: 0.95rem; }

/* ── Round header ── */
.round-header {
    background: linear-gradient(90deg, transparent, rgba(116,185,255,0.08), transparent);
    border-top: 1px solid rgba(116,185,255,0.2);
    border-bottom: 1px solid rgba(116,185,255,0.2);
    padding: 0.7rem; color: #74b9ff; font-weight: 800;
    font-size: 0.85rem; letter-spacing: 0.15em;
    text-align: center; text-transform: uppercase;
    margin: 1.5rem 0 1rem;
}

/* ── Score row ── */
.score-row {
    display: flex; align-items: center; justify-content: center;
    gap: 1rem; padding: 0.6rem 0; flex-wrap: wrap;
}
.score-pill {
    padding: 0.3rem 1.1rem; border-radius: 50px;
    font-weight: 800; font-size: 1rem; letter-spacing: 0.02em;
}
.for-pill { background: rgba(155,89,182,0.2); color: #c39bd3; border: 1px solid rgba(155,89,182,0.5); }
.against-pill { background: rgba(230,126,34,0.2); color: #f5a623; border: 1px solid rgba(230,126,34,0.5); }
.winner-pill { background: rgba(46,204,113,0.15); color: #2ecc71; border: 1px solid rgba(46,204,113,0.4);
    font-size: 0.8rem; padding: 0.3rem 0.9rem; border-radius: 50px; }

/* ── Fallacy badge ── */
.fallacy-badge {
    background: rgba(241,196,15,0.08); border: 1px solid rgba(241,196,15,0.4);
    border-radius: 50px; padding: 0.25rem 0.8rem;
    font-size: 0.75rem; color: #f1c40f; display: inline-block; margin: 0.2rem;
}

/* ── Winner banner ── */
.winner-banner {
    background: linear-gradient(135deg, #0d2818, #0f3320);
    border: 2px solid rgba(46,204,113,0.5);
    border-radius: 20px; padding: 2.5rem 2rem;
    text-align: center; margin: 1.5rem 0;
    box-shadow: 0 8px 30px rgba(46,204,113,0.15);
    position: relative; overflow: hidden;
}
.winner-banner::before {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, transparent, #2ecc71, transparent);
}
.winner-label { font-size: 0.75rem; letter-spacing: 0.2em; color: #636e72; text-transform: uppercase; }
.winner-name { font-size: 2.4rem; font-weight: 900; margin: 0.3rem 0; }
.winner-score-line { font-size: 1rem; color: #8892b0; margin-top: 0.3rem; }
.winner-summary { color: #a8b2d8; font-size: 0.95rem; line-height: 1.7;
    max-width: 600px; margin: 1rem auto 0; }

/* ── Stat card ── */
.stat-card {
    background: linear-gradient(145deg, #0d0d2b, #120d2e);
    border: 1px solid rgba(155,89,182,0.2);
    border-radius: 14px; padding: 1.2rem; text-align: center;
}
.stat-num { font-size: 2rem; font-weight: 900; }
.stat-label { font-size: 0.75rem; color: #636e72; text-transform: uppercase; letter-spacing: 0.08em; }

/* ── Rating card ── */
.rating-card {
    border-radius: 14px; padding: 1.2rem; text-align: center;
}
.for-rating-card { background: linear-gradient(135deg, #130a20, #1e1040); border: 1px solid rgba(155,89,182,0.3); }
.against-rating-card { background: linear-gradient(135deg, #1a0f00, #2a1800); border: 1px solid rgba(230,126,34,0.3); }
.rating-name { font-size: 0.8rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.1em; }
.rating-badge { font-size: 1.6rem; font-weight: 900; margin: 0.3rem 0; }
.rating-avg { font-size: 0.8rem; color: #636e72; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0a0a1a, #0d0d25) !important;
    border-right: 1px solid rgba(155,89,182,0.15) !important;
}
.sidebar-score-card {
    background: linear-gradient(145deg, #0f0f2e, #150f35);
    border-radius: 14px; padding: 1rem; text-align: center; margin: 0.3rem 0;
}
.sidebar-big-score { font-size: 2.8rem; font-weight: 900; line-height: 1; }
.sidebar-name { font-size: 0.75rem; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; }
.sidebar-label { font-size: 0.7rem; color: #636e72; margin-top: 0.2rem; }

/* ── Divider ── */
hr { border-color: rgba(155,89,182,0.15) !important; }

/* ── Spinner ── */
.stSpinner > div { border-top-color: #9b59b6 !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
SURPRISE_TOPICS = [
    "Pineapple belongs on pizza", "Cats are better than dogs",
    "Social media does more harm than good", "AI will replace all programmers",
    "Online classes are better than offline classes", "Money can buy happiness",
    "Homework should be banned", "Video games are a waste of time",
    "Space exploration is worth the cost", "Remote work is better than office work",
    "Cryptocurrency is the future of money", "Zoos should be abolished",
    "Electric vehicles will replace petrol cars by 2040", "Fast food is ruining society",
]

def init_state():
    defaults = {
        "debate_started": False, "debate_done": False,
        "topic": "", "max_rounds": 3, "current_round": 0,
        "arguments": [], "round_results": [], "raw_scores": [],
        "total_for": 0, "total_against": 0,
        "verdict": None, "state_obj": None, "stats": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("### ⚖️ Live Scoreboard")
    st.markdown("<hr>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"""<div class='sidebar-score-card'>
            <div class='sidebar-name' style='color:#c39bd3;'>ARIA</div>
            <div class='sidebar-big-score' style='color:#9b59b6;'>{st.session_state.total_for}</div>
            <div class='sidebar-label'>FOR</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class='sidebar-score-card'>
            <div class='sidebar-name' style='color:#f5a623;'>NEXUS</div>
            <div class='sidebar-big-score' style='color:#e67e22;'>{st.session_state.total_against}</div>
            <div class='sidebar-label'>AGAINST</div>
        </div>""", unsafe_allow_html=True)

    if st.session_state.debate_started:
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown(f"**Round:** `{st.session_state.current_round}` / `{st.session_state.max_rounds}`")
        st.markdown(f"**Topic:**")
        st.markdown(f"*{st.session_state.topic[:50]}{'...' if len(st.session_state.topic)>50 else ''}*")

    if st.session_state.round_results:
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown("**Round History**")
        for i, r in enumerate(st.session_state.round_results):
            fw = r["for_scores"]["total"]; aw = r["against_scores"]["total"]
            icon = "🟣" if fw > aw else "🟠" if aw > fw else "🤝"
            st.markdown(f"`R{i+1}` {icon} &nbsp; **{fw}** vs **{aw}**", unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)
    if st.button("🔄 New Debate", use_container_width=True):
        for k in list(st.session_state.keys()): del st.session_state[k]
        st.rerun()

# ─────────────────────────────────────────────
# HERO
# ─────────────────────────────────────────────
st.markdown("""
<div class='hero-wrap'>
    <div class='hero-title'>🎤 AI Debate Arena</div>
    <div class='hero-sub'>Two AIs argue any topic. You watch. Judge Solomon decides.</div>
    <div class='vs-badge'>
        <span class='vs-for'>ARIA</span>
        <span class='vs-dot'>⚔️</span>
        <span class='vs-against'>NEXUS</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# SETUP SCREEN
# ─────────────────────────────────────────────
if not st.session_state.debate_started:

    col1, col2 = st.columns([3, 2], gap="large")

    with col1:
        st.markdown("<div class='setup-card'>", unsafe_allow_html=True)
        st.markdown("<div class='section-label'>📢 Choose Your Topic</div>", unsafe_allow_html=True)
        topic_input = st.text_input("Enter your topic",
            placeholder="e.g. Social media does more harm than good...",
            label_visibility="collapsed")

        sc1, sc2 = st.columns([1, 3])
        with sc1:
            if st.button("🎲 Surprise Me!"):
                st.session_state["surprise_topic"] = random.choice(SURPRISE_TOPICS)
                st.rerun()

        if "surprise_topic" in st.session_state:
            st.markdown(f"""<div style='background:rgba(155,89,182,0.1);border:1px solid rgba(155,89,182,0.3);
                border-radius:10px;padding:0.6rem 1rem;margin-top:0.5rem;color:#c39bd3;font-size:0.9rem;'>
                🎲 <b>{st.session_state["surprise_topic"]}</b></div>""", unsafe_allow_html=True)
            topic_input = st.session_state["surprise_topic"]

        st.markdown("<br><div class='section-label'>💡 Popular Topics</div>", unsafe_allow_html=True)
        examples = [
            "Pineapple belongs on pizza", "AI will replace all programmers",
            "Homework should be banned", "Cats are better than dogs",
            "Remote work is better", "Money can buy happiness"
        ]
        cols = st.columns(3)
        for i, ex in enumerate(examples):
            with cols[i % 3]:
                if st.button(ex, key=f"ex_{i}", use_container_width=True):
                    st.session_state.topic = ex
                    st.session_state.max_rounds = 3
                    st.session_state.debate_started = True
                    st.session_state.state_obj = DebateState(topic=ex, max_rounds=3)
                    if "surprise_topic" in st.session_state: del st.session_state["surprise_topic"]
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("<div class='setup-card'>", unsafe_allow_html=True)
        st.markdown("<div class='section-label'>⚙️ Settings</div>", unsafe_allow_html=True)
        rounds = st.selectbox("Rounds", [3, 5, 7],
            format_func=lambda x: f"{x} rounds — {'Quick' if x==3 else 'Standard' if x==5 else 'Intense'}",
            label_visibility="collapsed")

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""<div style='background:rgba(255,255,255,0.03);border-radius:12px;padding:1rem;'>
            <div style='color:#8892b0;font-size:0.85rem;line-height:1.8;'>
            🟣 <b style='color:#c39bd3;'>ARIA</b> — argues <b>FOR</b><br>
            🟠 <b style='color:#f5a623;'>NEXUS</b> — argues <b>AGAINST</b><br>
            ⚖️ <b style='color:#74b9ff;'>Judge Solomon</b> — scores & decides
            </div></div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚀 START DEBATE", use_container_width=True, type="primary"):
            final_topic = topic_input.strip()
            if not final_topic:
                st.error("⚠️ Please enter a topic first!")
            else:
                st.session_state.topic = final_topic
                st.session_state.max_rounds = rounds
                st.session_state.debate_started = True
                st.session_state.state_obj = DebateState(topic=final_topic, max_rounds=rounds)
                if "surprise_topic" in st.session_state: del st.session_state["surprise_topic"]
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# DEBATE SCREEN
# ─────────────────────────────────────────────
elif st.session_state.debate_started and not st.session_state.debate_done:

    def render_arguments():
        for entry in st.session_state.arguments:
            side_class = "for-card" if entry["side"] == "FOR" else "against-card"
            header_class = "for-header" if entry["side"] == "FOR" else "against-header"
            name = "🟣 ARIA (FOR)" if entry["side"] == "FOR" else "🟠 NEXUS (AGAINST)"
            st.markdown(f"""<div class='{side_class}'>
                <div class='card-header {header_class}'>{name} &nbsp;·&nbsp; ROUND {entry['round']}</div>
                <div class='card-text'>{entry['text']}</div>
            </div>""", unsafe_allow_html=True)

            rn = entry["round"]
            if entry["side"] == "AGAINST" and len(st.session_state.round_results) >= rn:
                r = st.session_state.round_results[rn - 1]
                fs = r["for_scores"]["total"]; as_ = r["against_scores"]["total"]
                w = "🟣 ARIA wins" if fs > as_ else "🟠 NEXUS wins" if as_ > fs else "🤝 TIE"
                st.markdown(f"""<div class='score-row'>
                    <span class='score-pill for-pill'>ARIA &nbsp;{fs}</span>
                    <span style='color:#636e72;'>vs</span>
                    <span class='score-pill against-pill'>NEXUS &nbsp;{as_}</span>
                    <span class='winner-pill'>{w}</span>
                </div>""", unsafe_allow_html=True)
                if r["fallacies"]:
                    for f in r["fallacies"]:
                        st.markdown(f"<span class='fallacy-badge'>⚠️ [{f['side']}] {f['fallacy']}</span>", unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)

    render_arguments()

    state_obj = st.session_state.state_obj
    current_round = len(st.session_state.round_results) + 1

    if current_round <= st.session_state.max_rounds:
        label = "OPENING ARGUMENTS" if current_round == 1 else f"ROUND {current_round} REBUTTALS"
        st.markdown(f"<div class='round-header'>⚔️ &nbsp; {label}</div>", unsafe_allow_html=True)

        with st.spinner("🟣 ARIA is crafting argument..."):
            state_obj.current_round = current_round
            for_arg = get_opening_argument(st.session_state.topic, "FOR") if current_round == 1 \
                else get_rebuttal(st.session_state.topic, "FOR", state_obj.get_last_argument("AGAINST"), current_round)
            state_obj.add_argument("FOR", for_arg)
            st.session_state.arguments.append({"side": "FOR", "round": current_round, "text": for_arg})

        with st.spinner("🟠 NEXUS is crafting argument..."):
            against_arg = get_opening_argument(st.session_state.topic, "AGAINST") if current_round == 1 \
                else get_rebuttal(st.session_state.topic, "AGAINST", state_obj.get_last_argument("FOR"), current_round)
            state_obj.add_argument("AGAINST", against_arg)
            st.session_state.arguments.append({"side": "AGAINST", "round": current_round, "text": against_arg})

        with st.spinner("⚖️ Judge Solomon is deliberating..."):
            result = score_round(st.session_state.topic, for_arg, against_arg, current_round)
            st.session_state.round_results.append(result)
            st.session_state.raw_scores.append(result)
            state_obj.add_round_scores(current_round, result["for_scores"]["total"],
                                        result["against_scores"]["total"], result["fallacies"])
            st.session_state.total_for = state_obj.total_for
            st.session_state.total_against = state_obj.total_against
            st.session_state.current_round = current_round

        if current_round >= st.session_state.max_rounds:
            with st.spinner("⚖️ Judge Solomon is writing final verdict..."):
                verdict = get_final_verdict(state_obj.get_full_debate_text(), state_obj.total_for, state_obj.total_against)
                state_obj.winner = verdict["winner"]
                st.session_state.verdict = verdict
                st.session_state.stats = compute_stats(state_obj, st.session_state.raw_scores)
                st.session_state.state_obj = state_obj
                st.session_state.debate_done = True

        st.rerun()

# ─────────────────────────────────────────────
# RESULTS SCREEN
# ─────────────────────────────────────────────
elif st.session_state.debate_done:

    # All arguments
    for entry in st.session_state.arguments:
        side_class = "for-card" if entry["side"] == "FOR" else "against-card"
        header_class = "for-header" if entry["side"] == "FOR" else "against-header"
        name = "🟣 ARIA (FOR)" if entry["side"] == "FOR" else "🟠 NEXUS (AGAINST)"
        st.markdown(f"""<div class='{side_class}'>
            <div class='card-header {header_class}'>{name} &nbsp;·&nbsp; ROUND {entry['round']}</div>
            <div class='card-text'>{entry['text']}</div>
        </div>""", unsafe_allow_html=True)

        rn = entry["round"]
        if entry["side"] == "AGAINST" and len(st.session_state.round_results) >= rn:
            r = st.session_state.round_results[rn - 1]
            fs = r["for_scores"]["total"]; as_ = r["against_scores"]["total"]
            w = "🟣 ARIA wins" if fs > as_ else "🟠 NEXUS wins" if as_ > fs else "🤝 TIE"
            st.markdown(f"""<div class='score-row'>
                <span class='score-pill for-pill'>ARIA &nbsp;{fs}</span>
                <span style='color:#636e72;'>vs</span>
                <span class='score-pill against-pill'>NEXUS &nbsp;{as_}</span>
                <span class='winner-pill'>{w}</span>
            </div>""", unsafe_allow_html=True)
            if r["fallacies"]:
                for f in r["fallacies"]:
                    st.markdown(f"<span class='fallacy-badge'>⚠️ [{f['side']}] {f['fallacy']}</span>", unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)

    # Winner banner
    st.markdown("<hr>", unsafe_allow_html=True)
    verdict = st.session_state.verdict
    ws = verdict["winner"]; wn = verdict["winning_debater"]
    wc = "#9b59b6" if ws == "FOR" else "#e67e22"
    ws_score = st.session_state.total_for if ws == "FOR" else st.session_state.total_against
    ls_score = st.session_state.total_against if ws == "FOR" else st.session_state.total_for

    st.markdown(f"""<div class='winner-banner'>
        <div class='winner-label'>Judge Solomon Declares</div>
        <div class='winner-name' style='color:{wc};'>🏆 {wn} Wins!</div>
        <div class='winner-score-line'>{ws_score} pts &nbsp;·&nbsp; {ls_score} pts</div>
        <div class='winner-summary'>{verdict['verdict_summary']}</div>
    </div>""", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("""<div style='background:rgba(46,204,113,0.06);border:1px solid rgba(46,204,113,0.3);
            border-radius:12px;padding:1rem;'>
            <div style='color:#2ecc71;font-size:0.75rem;font-weight:700;letter-spacing:0.1em;
            text-transform:uppercase;margin-bottom:0.5rem;'>💡 Best Argument</div>""",
            unsafe_allow_html=True)
        st.markdown(f"*{verdict['best_argument']}*")
        st.markdown("</div>", unsafe_allow_html=True)
    with c2:
        st.markdown("""<div style='background:rgba(231,76,60,0.06);border:1px solid rgba(231,76,60,0.3);
            border-radius:12px;padding:1rem;'>
            <div style='color:#e74c3c;font-size:0.75rem;font-weight:700;letter-spacing:0.1em;
            text-transform:uppercase;margin-bottom:0.5rem;'>🚩 Worst Fallacy</div>""",
            unsafe_allow_html=True)
        st.markdown(f"*{verdict['worst_fallacy']}*")
        st.markdown("</div>", unsafe_allow_html=True)

    # Stats
    st.markdown("<br><hr>", unsafe_allow_html=True)
    st.markdown("<div style='font-size:1.2rem;font-weight:800;margin-bottom:1rem;'>📊 Debate Statistics</div>", unsafe_allow_html=True)
    stats = st.session_state.stats

    sc1, sc2, sc3, sc4 = st.columns(4)
    for col, label, fv, av in [
        (sc1, "Logic", stats["for_logic"], stats["against_logic"]),
        (sc2, "Evidence", stats["for_evidence"], stats["against_evidence"]),
        (sc3, "Persuasion", stats["for_persuasion"], stats["against_persuasion"]),
        (sc4, "Rounds Won", stats["for_wins"], stats["against_wins"]),
    ]:
        with col:
            winner_color = "#9b59b6" if fv >= av else "#e67e22"
            st.markdown(f"""<div class='stat-card'>
                <div class='stat-label'>{label}</div>
                <div class='stat-num' style='color:#9b59b6;'>{fv}</div>
                <div style='color:#636e72;font-size:0.8rem;'>vs</div>
                <div class='stat-num' style='color:#e67e22;'>{av}</div>
            </div>""", unsafe_allow_html=True)

    # Ratings
    st.markdown("<br>", unsafe_allow_html=True)
    rc1, rc2 = st.columns(2)
    fr, fe = stats["for_rating"]; ar, ae = stats["against_rating"]
    with rc1:
        st.markdown(f"""<div class='rating-card for-rating-card'>
            <div class='rating-name' style='color:#c39bd3;'>🟣 ARIA</div>
            <div class='rating-badge' style='color:#9b59b6;'>{fe} {fr}</div>
            <div class='rating-avg'>avg {stats['for_avg']:.1f} pts / round</div>
        </div>""", unsafe_allow_html=True)
    with rc2:
        st.markdown(f"""<div class='rating-card against-rating-card'>
            <div class='rating-name' style='color:#f5a623;'>🟠 NEXUS</div>
            <div class='rating-badge' style='color:#e67e22;'>{ae} {ar}</div>
            <div class='rating-avg'>avg {stats['against_avg']:.1f} pts / round</div>
        </div>""", unsafe_allow_html=True)

    # Chart
    st.markdown("<br><hr>", unsafe_allow_html=True)
    st.markdown("<div style='font-size:1.2rem;font-weight:800;margin-bottom:1rem;'>📈 Performance Chart</div>", unsafe_allow_html=True)
    try:
        chart_file = generate_chart(st.session_state.state_obj, st.session_state.raw_scores, st.session_state.topic)
        st.image(chart_file, use_container_width=True)
    except Exception as e:
        st.error(f"Chart error: {e}")

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🔄 Start New Debate", type="primary"):
        for k in list(st.session_state.keys()): del st.session_state[k]
        st.rerun()
