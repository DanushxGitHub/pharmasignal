"""PharmaSignal — three-page dashboard (Kelder-style deep-blue theme).

Page 1  Home           what the tool does, the data, the method
Page 2  Inputs         the values fixed before counting, and your choices
Page 3  Visualisation  the scored pair, the ranking and the charts

Run:  python -m streamlit run src/app.py
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import config, data

st.set_page_config(page_title="PharmaSignal", page_icon="🩺", layout="wide")

BLUE = "#6ea8ff"
ACCENT = "#d4ff3f"
GREY = "#9fb6e8"
LIME = "#d4ff3f"

PAGES = ["Home", "Inputs", "Visualisation"]

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* page: deep navy to bright blue, like the Kelder page */
    .stApp {
        background: linear-gradient(180deg, #020a26 0%, #05133f 26%, #0b2c82 56%,
                    #1849b8 78%, #2a66d8 100%);
        background-attachment: fixed;
        font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
    }
    [data-testid="stHeader"] {background: transparent;}
    [data-testid="stToolbar"] {display: none;}
    .block-container {padding-top: 1.1rem; padding-left: 1.5rem !important;
        padding-right: 1.5rem !important; max-width: 1300px; position: relative; z-index: 2;}
    h1, h2, h3, h4, h5, h6 {color: #ffffff; letter-spacing: -0.02em;}
    p, label, .stMarkdown {color: #d7e3ff;}

    /* pulsing halftone dots on the left and right edges */
    .halftone {position: fixed; top: 8%; height: 78%; width: 21vw; pointer-events: none;
               z-index: 0;
               background-image: radial-gradient(circle, rgba(255,255,255,0.85) 1.5px,
                                 transparent 2.3px);
               background-size: 14px 14px;
               animation: pulse 3.2s ease-in-out infinite alternate;}
    .halftone.left {left: 0;
        -webkit-mask-image: radial-gradient(ellipse 90% 75% at 0% 45%, #000 15%, transparent 72%);
        mask-image: radial-gradient(ellipse 90% 75% at 0% 45%, #000 15%, transparent 72%);}
    .halftone.right {right: 0;
        -webkit-mask-image: radial-gradient(ellipse 90% 75% at 100% 45%, #000 15%, transparent 72%);
        mask-image: radial-gradient(ellipse 90% 75% at 100% 45%, #000 15%, transparent 72%);}
    @keyframes pulse {from {opacity: 0.28;} to {opacity: 0.85;}}

    /* top bar */
    .brand {font-size: 1.5rem; font-weight: 600; color: #fff; letter-spacing: -0.02em;
            padding-top: 0.2rem; display: flex; align-items: center; gap: 0.5rem;}
    .brand .mark {display: inline-flex; gap: 3px; align-items: flex-end; height: 22px;}
    .brand .mark i {display: block; width: 7px; border-radius: 2px; background: #fff;}
    .brand .mark i:first-child {background: #d4ff3f; height: 15px;}
    .brand .mark i:last-child {height: 22px;}
    .st-key-topnav [data-testid="stHorizontalBlock"] {flex-wrap: nowrap !important;
        align-items: center; gap: 0.25rem;}
    .st-key-topnav [data-testid="stColumn"] {min-width: 0 !important; width: auto !important;
        flex: 0 0 auto !important;}
    .st-key-topnav [data-testid="stColumn"]:first-child {flex: 1 1 auto !important;}
    /* header links are plain text: no boxes, no icons */
    .st-key-topnav {padding-top: 0.35rem;}
    .st-key-topnav button, .st-key-topnav button[kind="secondary"],
    .st-key-topnav button[kind="primary"] {background: transparent !important;
        border: none !important; border-radius: 0 !important; box-shadow: none !important;
        color: #b9c8ea !important; font-weight: 400 !important; padding: 0.25rem 0.4rem !important;
        min-height: 0 !important; white-space: nowrap;}
    .st-key-topnav button p {white-space: nowrap; overflow: visible; text-overflow: clip;
        font-size: 0.95rem; color: inherit !important;}
    .st-key-topnav button[kind="secondary"] p {color: #b9c8ea !important;}
    .st-key-topnav button[kind="secondary"]:hover p {color: #ffffff !important;}
    .st-key-topnav button[kind="primary"] p {color: #ffffff !important;
        border-bottom: none; text-decoration: underline; text-decoration-color: #d4ff3f;
        text-decoration-thickness: 1.5px; text-underline-offset: 5px;}
    .st-key-topnav button[kind="secondary"]:hover {color: #ffffff !important;}
    .st-key-topnav button[kind="secondary"]:hover p {text-decoration: underline;
        text-underline-offset: 4px;}
    .st-key-topnav button[kind="primary"] {color: #ffffff !important;}
    .st-key-topnav button[kind="primary"] p {border-bottom: 1px solid #d4ff3f;
        padding-bottom: 2px;}
    .st-key-topnav .brand {white-space: nowrap; overflow: hidden; text-overflow: ellipsis;}
    /* clickable logo: looks like the brand text, not a button */
    .st-key-topnav .st-key-brandhome button[kind="secondary"],
    .st-key-topnav .st-key-brandhome button[kind="secondary"]:hover,
    .st-key-topnav .st-key-brandhome button[kind="secondary"]:focus-visible {
        background: transparent !important; border: none !important;
        box-shadow: none !important; padding: 0.2rem 0 !important;
        min-height: 0 !important; border-radius: 0 !important;
        color: #ffffff !important; cursor: pointer;}
    .st-key-topnav .st-key-brandhome button p {
        font-size: 1.5rem !important; font-weight: 600 !important; letter-spacing: -0.02em !important;
        color: #ffffff !important; line-height: 1.2 !important; margin: 0 !important;
        display: inline-flex; align-items: center; gap: 0.45rem;}
    .st-key-topnav .st-key-brandhome button p::before {
        content: ""; display: inline-block; width: 17px; height: 22px;
        background: linear-gradient(#d4ff3f, #d4ff3f) 0 100% / 7px 15px no-repeat,
                    linear-gradient(#ffffff, #ffffff) 10px 100% / 7px 22px no-repeat;
        border-radius: 2px;}
    .st-key-topnav .st-key-brandhome button:hover p {color: #dbe6ff !important;}
    @media (max-width: 660px) {
        .st-key-topnav [data-testid="stColumn"]:last-child {display: none;}
        .st-key-topnav button[kind="secondary"], .st-key-topnav button[kind="primary"] {
            padding: 0.22rem 0.3rem !important;}
        .st-key-topnav button p {font-size: 0.82rem;}
        .st-key-topnav .brand {font-size: 1.02rem; gap: 0.35rem;}
        .st-key-topnav .st-key-brandhome button p {font-size: 1.02rem !important; gap: 0.35rem;}
        .st-key-topnav .st-key-brandhome button p::before {width: 14px; height: 18px;
            background: linear-gradient(#d4ff3f, #d4ff3f) 0 100% / 6px 12px no-repeat,
                        linear-gradient(#ffffff, #ffffff) 8px 100% / 6px 18px no-repeat;}
        .st-key-topnav .brand .mark {height: 18px;}
        .st-key-topnav .brand .mark i {width: 6px;}
        .st-key-topnav .brand .mark i:first-child {height: 12px;}
    }

    /* buttons */
    .stButton > button, .stDownloadButton > button {border-radius: 12px; font-weight: 600;
        padding: 0.62rem 1.3rem;}
    .stButton > button p, .stDownloadButton > button p {color: inherit !important;}
    .stButton > button[kind="primary"] {background: #d4ff3f; color: #06143f;
        border: 1px solid #d4ff3f; box-shadow: 0 8px 30px rgba(212,255,63,0.28);}
    .stButton > button[kind="primary"]:hover, .stButton > button[kind="primary"]:focus-visible {
        background: #ffffff; border-color: #ffffff; color: #06143f;
        box-shadow: 0 8px 30px rgba(255,255,255,0.3);}
    .stButton > button[kind="secondary"] {background: rgba(255,255,255,0.04); color: #fff;
        border: 1px solid rgba(255,255,255,0.45);}
    .stButton > button[kind="secondary"]:hover, .stButton > button[kind="secondary"]:focus-visible,
    .stDownloadButton > button:hover, .stDownloadButton > button:focus-visible {
        border-color: #ffffff; background: #ffffff; color: #06143f;}

    /* hero — centred, no card, the gradient is the backdrop */
    .st-key-hero {padding: 2.6rem 0.5rem 0.6rem 0.5rem; margin-bottom: 0;}
    .hero-inner {text-align: center; max-width: 56rem; margin: 0 auto;}
    .eyebrow {display: inline-flex; align-items: center; gap: 0.45rem;
              background: rgba(6,20,63,0.45); border: 1px solid rgba(160,190,255,0.28);
              color: #dbe6ff; font-size: 0.82rem; font-weight: 500;
              padding: 0.38rem 0.95rem; border-radius: 999px; margin-bottom: 1.4rem;
              backdrop-filter: blur(6px);}
    .eyebrow .ico {color: #d4ff3f;}
    .hero-title {font-size: clamp(2.3rem, 5vw, 4rem); line-height: 1.06; font-weight: 500;
                 color: #fff; letter-spacing: -0.035em; margin: 0 0 1.2rem 0;}
    .hero-sub {color: #c9d9fb; font-size: 1.05rem; line-height: 1.6; max-width: 40rem;
               margin: 0 auto 0.4rem auto;}
    .st-key-hero-btns {max-width: 30rem; margin: 0.9rem auto 0 auto;}

    /* tilted dashboard preview */
    .st-key-mockwrap {perspective: 1500px; margin-top: 1.6rem;}
    .mock {transform-origin: 50% 0%; animation: tiltIn 1.1s cubic-bezier(.2,.7,.2,1) both;
           background: linear-gradient(180deg, #0a2c78 0%, #0d3a9c 55%, #1448b8 100%);
           border: 1px solid rgba(160,195,255,0.35); border-bottom: none;
           border-radius: 22px 22px 0 0; padding: 1.4rem 1.6rem 1.3rem 1.6rem;
           box-shadow: 0 -12px 90px rgba(120,170,255,0.35), 0 30px 80px rgba(0,0,0,0.4);
           position: relative; color: #eaf1ff;}
    @keyframes tiltIn {
        from {opacity: 0; transform: rotateX(34deg) translateY(70px) scale(0.95);}
        to   {opacity: 1; transform: rotateX(7deg) translateY(0) scale(1);}
    }
    .mock-top {display: flex; justify-content: space-between; align-items: flex-start;
               gap: 1rem; flex-wrap: wrap;}
    .mock-label {font-size: 0.78rem; color: #a9c1f5;}
    .mock-big {font-size: 2.7rem; font-weight: 500; color: #fff; letter-spacing: -0.03em;
               line-height: 1.1;}
    .mock-sub2 {font-size: 0.82rem; color: #b7cbf3; margin-top: 0.15rem;}
    .mock-badge {background: rgba(212,255,63,0.12); border: 1px solid rgba(212,255,63,0.55);
                 color: #d4ff3f; border-radius: 999px; padding: 0.38rem 0.9rem;
                 font-size: 0.8rem; font-weight: 600; white-space: nowrap;}
    .mock-badge b {color: #fff;}
    .mock-tabs {display: inline-flex; gap: 0.2rem; background: rgba(4,16,54,0.55);
                border-radius: 999px; padding: 0.22rem; margin-top: 0.9rem;}
    .mock-tabs span {font-size: 0.72rem; color: #b7cbf3; padding: 0.22rem 0.7rem;
                     border-radius: 999px;}
    .mock-tabs span.on {background: #eaf1ff; color: #0a2c78; font-weight: 600;}
    /* year picker and expand control above the home chart */
    .st-key-mockwrap [data-testid="stSelectbox"] label p {font-size: 0.74rem; color: #c9d9fb;
        text-transform: uppercase; letter-spacing: 0.06em;}
    .st-key-mockwrap [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
        background: rgba(4,16,54,0.6) !important;
        border: 1px solid rgba(160,195,255,0.4) !important;
        border-radius: 999px !important; min-height: 40px; color: #eaf1ff !important;
        font-size: 0.88rem; font-weight: 500;}
    .st-key-mockwrap [data-testid="stSelectbox"] div[data-baseweb="select"] svg {fill: #cfe0ff;}
    .st-key-mockwrap [data-testid="stSelectbox"] [data-baseweb="popover"] * {color: #06143f;}
    .st-key-home_expand button {border-radius: 999px !important; min-height: 40px;
        padding: 0.35rem 1rem !important; font-size: 0.84rem; width: 100%;}
    .silk {width: 100%; height: 150px; display: block; margin-top: 0.4rem;}
    .silk .area {fill: url(#silkfillsm);}
    .silk.big .area {fill: url(#silkfillbig);}
    .silk .line {fill: none; stroke: #eaf1ff; stroke-width: 2.2; stroke-linecap: round;
                 stroke-linejoin: round;
                 stroke-dasharray: 1600; stroke-dashoffset: 1600;
                 animation: draw 2.2s 0.35s cubic-bezier(.3,.7,.2,1) forwards;}
    .silk .dot {fill: #d4ff3f; filter: drop-shadow(0 0 6px rgba(212,255,63,0.8));
                animation: pop 0.5s 1.4s both;}
    .silk .ring {fill: none; stroke: #d4ff3f; stroke-width: 2; opacity: 0;
                 transform-origin: center; transform-box: fill-box;
                 animation: ping 1.6s 1.3s ease-out infinite;}
    .silk.big {height: 330px; margin-top: 0.8rem;}
    .silk.big .line {stroke-width: 3;}
    @keyframes draw {to {stroke-dashoffset: 0;}}
    @keyframes pop {from {opacity: 0; transform: scale(0.4); transform-origin: center;}
                    to {opacity: 1; transform: scale(1);}}
    @keyframes ping {0% {opacity: 0.9; transform: scale(1);}
                     100% {opacity: 0; transform: scale(3.4);}}
    .expand-panel {background: linear-gradient(180deg, #0a2c78 0%, #0d3a9c 55%, #1448b8 100%);
        border: 1px solid rgba(160,195,255,0.35); border-radius: 22px;
        padding: 1.5rem 1.7rem 1.4rem 1.7rem; margin-top: 1.2rem;
        box-shadow: 0 -12px 90px rgba(120,170,255,0.35), 0 30px 80px rgba(0,0,0,0.4);
        color: #eaf1ff; transform-origin: 50% 0%;
        animation: expandIn 0.65s cubic-bezier(.2,.85,.2,1) both;}
    @keyframes expandIn {
        0% {opacity: 0; transform: scale(0.8) translateY(46px);
            clip-path: inset(0 10% 0 10% round 22px);}
        55% {opacity: 1;}
        100% {opacity: 1; transform: scale(1) translateY(0);
              clip-path: inset(0 0 0 0 round 22px);}
    }
    .expand-note {font-size: 0.78rem; color: #b7cbf3; margin-top: 0.5rem;}
    .mock-axis {display: flex; justify-content: space-between; font-size: 0.68rem;
                color: #8fa9dd; margin-top: -0.3rem; padding: 0 0.1rem;}
    .bars {margin-top: 1rem; border-top: 1px solid rgba(160,195,255,0.2); padding-top: 0.8rem;}
    .mbar-row {display: flex; align-items: center; gap: 0.6rem; margin: 0.34rem 0;
               font-size: 0.8rem;}
    .mbar-label {width: 8rem; color: #cdd9f7;}
    .mbar {flex: 1; height: 7px; background: rgba(255,255,255,0.12); border-radius: 999px;
           overflow: hidden;}
    .mbar i {display: block; height: 100%; border-radius: 999px; background: #6ea8ff;}
    .mbar i.flag {background: #d4ff3f;}
    .mbar-v {width: 5.4rem; text-align: right; color: #eaf1ff; font-weight: 500;}
    /* per-medicine bars for a selected year */
    .dbars {margin-top: 0.7rem;}
    .dbar-row {display: grid; grid-template-columns: 8.5rem 1fr 4.2rem; align-items: center;
               gap: 0.7rem; margin: 0.32rem 0; font-size: 0.82rem;}
    .dbar-name {color: #cdd9f7; text-transform: capitalize; white-space: nowrap;}
    .dbar-track {height: 12px; background: rgba(255,255,255,0.12); border-radius: 999px;
                 overflow: hidden;}
    .dbar-track i {display: block; height: 100%; border-radius: 999px; background: #6ea8ff;
                   transform-origin: left center; animation: barIn 0.7s cubic-bezier(.2,.7,.2,1) both;
                   animation-delay: calc(var(--i, 0) * 60ms);}
    .dbar-track i.top {background: linear-gradient(90deg, #b9e62e, #d4ff3f);}
    .dbar-val {text-align: right; color: #eaf1ff; font-weight: 500; white-space: nowrap;}
    @keyframes barIn {from {transform: scaleX(0);} to {transform: scaleX(1);}}
    .dbars.big {margin-top: 1rem;}
    .dbars.big .dbar-row {grid-template-columns: 12rem 1fr 6rem; font-size: 1rem;
        gap: 1rem; margin: 0.7rem 0;}
    .dbars.big .dbar-track {height: 20px;}

    /* glass cards */
    .feat {background: rgba(8,24,72,0.55); border: 1px solid rgba(150,185,255,0.22);
           border-radius: 16px; padding: 1.2rem 1.3rem; height: 100%;
           backdrop-filter: blur(8px);}
    .feat h4 {margin: 0 0 0.5rem 0; color: #fff; font-size: 1.02rem; font-weight: 600;}
    .feat ul {margin: 0; padding-left: 1.1rem; color: #c7d6f7; font-size: 0.9rem;
              line-height: 1.7;}
    .feat b {color: #fff;}

    .banner {background: rgba(212,255,63,0.08); border-left: 4px solid #d4ff3f;
             padding: 0.8rem 1rem; border-radius: 8px; color: #e6f0c8; font-size: 0.92rem;
             margin-bottom: 1rem;}
    .card {background: rgba(8,24,72,0.55); border: 1px solid rgba(150,185,255,0.22);
           border-radius: 16px; padding: 1rem 1.05rem; height: 100%;
           backdrop-filter: blur(8px);}
    .card .label {font-size: 0.76rem; color: #9fb6e8; text-transform: uppercase;
                  letter-spacing: 0.05em;}
    .card .value {font-size: 1.8rem; font-weight: 500; color: #fff; letter-spacing: -0.02em;}
    .card .note {font-size: 0.74rem; color: #93a9d6;}
    .step {background: rgba(8,24,72,0.55); border: 1px solid rgba(150,185,255,0.22);
           border-radius: 16px; padding: 0.95rem 1.05rem; font-size: 0.9rem;
           color: #c7d6f7; height: 100%; backdrop-filter: blur(8px); line-height: 1.6;}
    .step b {color: #d4ff3f; font-weight: 600;}
    .pill {display: inline-block; background: rgba(110,168,255,0.16); color: #cfe0ff;
           border: 1px solid rgba(110,168,255,0.3); border-radius: 999px;
           padding: 0.15rem 0.65rem; font-size: 0.78rem; margin: 0.15rem 0.2rem 0 0;}

    div[data-testid="stExpander"] {background: rgba(8,24,72,0.45);
        border: 1px solid rgba(150,185,255,0.22); border-radius: 14px;}
    div[data-testid="stExpander"] summary {color: #eaf0ff;}
    div[data-testid="stDataFrame"] {border-radius: 12px; overflow: hidden;}
    hr {border-color: rgba(150,185,255,0.2);}
    footer {visibility: hidden;}
    @media (max-width: 700px) {
        .halftone {display: none;}
        .mock-big {font-size: 2.1rem;}
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def get_totals():
    return data.load_totals()


@st.cache_data(show_spinner=False)
def get_table(name):
    return data.load_table(name)


try:
    totals = get_totals()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

drugs = list(config.DRUGS) + [data.CLASS]
events = list(config.EVENTS)

# ---------------------------------------------------------------- state
if "page" not in st.session_state:
    st.session_state.page = PAGES[0]
st.session_state.setdefault("drug", "pembrolizumab")
st.session_state.setdefault("event", "Colitis")
st.session_state.setdefault("min_cases", config.MIN_CASES)
st.session_state.setdefault("min_prr", config.MIN_PRR)
st.session_state.setdefault("home_year", "All years")
st.session_state.setdefault("home_expanded", False)


def goto(page: str) -> None:
    st.session_state.page = page


def toggle_home_expand() -> None:
    st.session_state.home_expanded = not st.session_state.get("home_expanded", False)


def dark(fig, height=None):
    """Transparent dark look for every chart so it sits on the blue page."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#dbe6ff", family="Inter, Segoe UI, sans-serif"),
        height=height if height else fig.layout.height,
    )
    return fig


def show_chart(container, fig, key: str, height=None) -> None:
    """Show a dark chart with a camera icon and a PNG download button."""
    fig = dark(fig)
    if height is not None:
        fig.update_layout(height=height)
    h = int(fig.layout.height or 400)
    container.plotly_chart(
        fig, width="stretch",
        config={"displaylogo": False,
                "toImageButtonOptions": {"format": "png",
                                         "filename": f"pharmasignal_{key}",
                                         "scale": 2}},
    )
    export = go.Figure(fig)
    export.update_layout(paper_bgcolor="#06143f")
    png = export.to_image(format="png", width=1150, height=h, scale=2)
    container.download_button(
        "Download chart (PNG)", data=png, file_name=f"pharmasignal_{key}.png",
        mime="image/png", key=f"dl_{key}", on_click="ignore",
    )


def nav() -> None:
    """Top bar: brand left, page links in the middle, one outlined button right."""
    with st.container(key="topnav"):
        cols = st.columns([3.2, 1.1, 1.1, 1.5, 1.4], vertical_alignment="center")
        cols[0].button(
            "PharmaSignal",
            key="brandhome",
            type="secondary",
            on_click=goto,
            args=(PAGES[0],),
        )
        for col, page in zip(cols[1:4], PAGES):
            col.button(
                page,
                key=f"nav_{page}",
                type="primary" if st.session_state.page == page else "secondary",
                on_click=goto,
                args=(page,),
                width="stretch",
            )
        cols[4].button(
            "Get started",
            key="nav_cta",
            type="secondary",
            on_click=goto,
            args=(PAGES[1],),
            width="stretch",
        )


def disclaimer() -> None:
    st.markdown(
        '<div class="banner"><b>For research review only.</b> This tool compares how often '
        "drug–event pairs are <i>reported</i>. It does not prove that a drug caused an event, "
        "does not give a risk per patient, and does not recommend treatment. A flag is an "
        "early warning for a reviewer.</div>",
        unsafe_allow_html=True,
    )


nav()
st.write("")

# ================================================================ PAGE 1
if st.session_state.page == "Home":
    home_scores = data.scored_pairs(totals)
    cls_home = home_scores[home_scores["drug"] == data.CLASS].sort_values(
        "prr", ascending=False
    )
    n_flag = int(cls_home["flag"].sum())
    top_prr = float(cls_home["prr"].max())
    bars = "".join(
        f'<div class="mbar-row"><span class="mbar-label">{r.event}</span>'
        f'<span class="mbar"><i class="{"flag" if r.flag else ""}" '
        f'style="width:{max(8, round(r.prr / top_prr * 100))}%"></i></span>'
        f'<span class="mbar-v">PRR {r.prr:.1f}</span></div>'
        for r in cls_home.head(4).itertuples(index=False)
    )

    # Suspect-drug reports per year, from the trend table.
    trends_home = get_table("trends")
    yearly = (trends_home.groupby("year", as_index=False)["all_reports"].max()
              .sort_values("year"))
    years = yearly["year"].astype(int).tolist()
    vals = yearly["all_reports"].astype(float).tolist()
    drug_years = get_table("drug_years")
    class_years = get_table("class_years")

    def fmt_count(v: float) -> str:
        if v >= 1e6:
            return f"{v / 1e6:.2f}M"
        if v >= 1e3:
            return f"{v / 1e3:.0f}k"
        return f"{v:.0f}"

    def silk_chart(big: bool = False) -> str:
        """SVG line of suspect-drug reports for all years."""
        w, h, pad = 1000.0, (300.0 if big else 150.0), (12.0 if big else 8.0)
        vmax = max(vals) if vals else 1.0
        pts = [
            (pad + (w - 2 * pad) * (i / max(1, len(vals) - 1)),
             h - pad - (h - 2 * pad) * (v / vmax))
            for i, v in enumerate(vals)
        ]
        d = " ".join(
            (f"M {x:.1f} {y:.1f}" if i == 0 else f"L {x:.1f} {y:.1f}")
            for i, (x, y) in enumerate(pts)
        )
        area = f"{d} L {pts[-1][0]:.1f} {h:.1f} L {pts[0][0]:.1f} {h:.1f} Z" if pts else ""
        dx, dy = pts[-1] if pts else (0, 0)
        grad = "silkfillbig" if big else "silkfillsm"
        return (
            f'<svg class="silk{" big" if big else ""}" viewBox="0 0 {w:.0f} {h:.0f}" '
            'preserveAspectRatio="none">'
            f'<defs><linearGradient id="{grad}" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0%" stop-color="#eaf1ff" stop-opacity="0.30"/>'
            '<stop offset="100%" stop-color="#eaf1ff" stop-opacity="0"/>'
            '</linearGradient></defs>'
            f'<path class="area" d="{area}" fill="url(#{grad})"/>'
            f'<path class="line" d="{d}"/>'
            f'<circle class="ring" cx="{dx:.1f}" cy="{dy:.1f}" r="6"/>'
            f'<circle class="dot" cx="{dx:.1f}" cy="{dy:.1f}" r="5"/>'
            '</svg>'
        )

    def drug_bars(yr: pd.DataFrame, selected: str, big: bool = False) -> str:
        """Bars of suspect-drug reports for each medicine in one year."""
        yr = yr.sort_values("reports", ascending=False)
        top = max(1, int(yr["reports"].max())) if len(yr) else 1
        rows_html = "".join(
            f'<div class="dbar-row"><span class="dbar-name">{r.drug}</span>'
            f'<span class="dbar-track"><i class="{"top" if i == 0 else ""}" '
            f'style="--i:{i}; width:{r.reports / top * 100:.1f}%"></i></span>'
            f'<span class="dbar-val">{int(r.reports):,}</span></div>'
            for i, r in enumerate(yr.itertuples(index=False))
        )
        return (
            f'<div class="dbars{" big" if big else ""}" role="img" '
            f'aria-label="Reports per medicine in {selected}">{rows_html}</div>'
        )

    axis_years = years[::max(1, len(years) // 6)]
    if years and axis_years and axis_years[-1] != years[-1]:
        axis_years = axis_years + [years[-1]]
    axis = "".join(f"<span>{y}</span>" for y in axis_years)

    with st.container(key="hero"):
        st.markdown('<div class="halftone left"></div>'
                    '<div class="halftone right"></div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="hero-inner">'
            '<div class="eyebrow"><span class="ico">◆</span>FDA FAERS reports · '
            f'{config.PERIOD_START[:4]}–{config.PERIOD_END[:4]} · '
            f'{len(config.DRUGS)} checkpoint inhibitors</div>'
            '<div class="hero-title">Safety signals that show '
            'while the data waits</div>'
            '<div class="hero-sub">PharmaSignal counts how often each cancer '
            'immunotherapy is reported with eight immune-related events. It scores '
            'every medicine–event pair, ranks the signals, and shows the counts '
            'behind every score.</div></div>',
            unsafe_allow_html=True,
        )
        with st.container(key="hero-btns"):
            b1, b2 = st.columns([1.05, 1.15])
            b1.button("Get started  →", type="primary", on_click=goto, args=(PAGES[1],),
                      width="stretch")
            b2.button("Open visualisation", type="secondary", on_click=goto,
                      args=(PAGES[2],), width="stretch")

    year_options = ["All years"] + [str(y) for y in years]
    with st.container(key="mockwrap"):
        cc1, cc2 = st.columns([1.35, 1], vertical_alignment="bottom")
        with cc1:
            st.selectbox("Year", year_options, key="home_year")
        sel = st.session_state.home_year if st.session_state.home_year in year_options else "All years"
        with cc2:
            st.button("⤡ Collapse chart" if st.session_state.home_expanded else "⤢ Expand chart",
                      key="home_expand", type="secondary", on_click=toggle_home_expand)

        if sel == "All years":
            big_lbl = "Reports in period"
            big_num = f"{totals['n_total'] / 1e6:.2f}M"
            big_sub = (f"{totals['class_total']:,} reports name a checkpoint inhibitor "
                       "· suspect role")
            chart_html = f'{silk_chart()}<div class="mock-axis">{axis}</div>'
            chart_html_big = f'{silk_chart(big=True)}<div class="mock-axis">{axis}</div>'
        else:
            cy = class_years[class_years["year"].astype(int) == int(sel)]
            yv = float(cy["reports"].iloc[0]) if len(cy) else 0.0
            big_lbl = f"Reports in {sel}"
            big_num = fmt_count(yv)
            big_sub = "Reports naming a checkpoint inhibitor as the suspect drug"
            year_df = drug_years[drug_years["year"].astype(int) == int(sel)]
            chart_html = drug_bars(year_df, sel)
            chart_html_big = drug_bars(year_df, sel, big=True)

        st.markdown(
            '<div class="mock">'
            '<div class="mock-top">'
            f'<div><div class="mock-label">{big_lbl}</div>'
            f'<div class="mock-big">{big_num}</div>'
            f'<div class="mock-sub2">{big_sub}</div></div>'
            f'<div class="mock-badge"><b>{n_flag}</b> of {len(cls_home)} events flagged</div>'
            '</div>'
            f'{chart_html}'
            f'<div class="bars">{bars}</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        if st.session_state.home_expanded:
            if sel == "All years":
                note = ("The line shows suspect-drug reports per year. Counts come from the "
                        "FDA FAERS data in the project. "
                        + (f"The {years[-1]} count is partial: data was collected in "
                           f"{totals.get('collected', 'n/a')[:7]}." if years else ""))
            else:
                note = (f"Bars show reports that name each medicine as the suspect drug "
                        f"in {sel}. One report can name more than one medicine. "
                        + (f"The {sel} counts are partial: data was collected in "
                           f"{totals.get('collected', 'n/a')[:7]}." if sel == str(years[-1]) else ""))
            st.markdown(
                f'<div class="expand-panel" role="region" aria-label="Expanded chart">'
                '<div class="mock-top">'
                f'<div><div class="mock-label">{big_lbl}</div>'
                f'<div class="mock-big">{big_num}</div>'
                f'<div class="mock-sub2">{big_sub}</div></div>'
                f'<div class="mock-badge"><b>{n_flag}</b> of {len(cls_home)} events flagged</div>'
                '</div>'
                f'{chart_html_big}'
                f'<div class="expand-note">{note}</div>'
                '</div>',
                unsafe_allow_html=True,
            )

    if sel != "All years":
        st.markdown(f"##### Reports by medicine — {sel}")
        st.caption("Reports that name each medicine as the suspect drug in that year. "
                   "One report can name more than one medicine.")
        yr_plot = year_df.sort_values("reports")
        fig = px.bar(
            yr_plot, x="reports", y="drug", orientation="h",
            text=yr_plot["reports"].map("{:,}".format),
            labels={"x": "Reports", "y": ""},
        )
        fig.update_traces(
            marker_color=[ACCENT if d == yr_plot["drug"].iloc[-1] else "#5f7bb5"
                          for d in yr_plot["drug"]],
            textposition="outside", cliponaxis=False,
        )
        fig.update_layout(height=380, margin=dict(l=0, r=60, t=10, b=0),
                          showlegend=False, xaxis_title="Reports",
                          yaxis_title="")
        show_chart(st, fig, f"home_drugs_{sel}")

    st.write("")
    disclaimer()

    feats = [
        (
            "What the tool does",
            "<ul><li>Counts how often each medicine–event pair is reported.</li>"
            "<li>Scores every pair with PRR, ROR and a confidence interval.</li>"
            "<li>Ranks the pairs and marks the ones that need review.</li>"
            "<li>Shows the counts behind every score, so you can check it.</li></ul>",
        ),
        (
            "Scope",
            f"<ul><li><b>{len(config.DRUGS)} medicines:</b> immune checkpoint inhibitors.</li>"
            f"<li><b>{len(config.EVENTS)} events:</b> immune-related, so the cancer itself "
            "cannot create the signal.</li>"
            f"<li><b>Period:</b> {config.PERIOD_START[:4]} to {config.PERIOD_END[:4]}.</li>"
            "<li>The method is general. This class is the case study.</li></ul>",
        ),
        (
            "Data at a glance",
            f"<ul><li>Reports in period: <b>{totals['n_total']:,}</b></li>"
            f"<li>Reports naming a checkpoint inhibitor: <b>{totals['class_total']:,}</b></li>"
            f"<li>Drug–event pairs scored: <b>{len(config.DRUGS) * len(config.EVENTS)}</b></li>"
            f"<li>Data collected: <b>{totals.get('collected', 'n/a')[:10]}</b></li></ul>",
        ),
    ]
    for col, (title, body) in zip(st.columns(3), feats):
        col.markdown(
            f'<div class="feat"><h4>{title}</h4>{body}</div>', unsafe_allow_html=True
        )

    st.write("")
    st.markdown("#### How to use this site")
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown(
            '<div class="step"><b>1 · Home</b><br>Read what the tool does, the data it uses '
            "and the limits. The rest of the site assumes this page.</div>",
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            '<div class="step"><b>2 · Inputs</b><br>See the values fixed before counting. '
            "Then pick the medicine, the event and the flag rule.</div>",
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            '<div class="step"><b>3 · Visualisation</b><br>Read the four counts, the ratios, '
            "the ranking, the trend and the reporting profile.</div>",
            unsafe_allow_html=True,
        )

    with st.expander("Method, formulas and limits"):
        st.markdown(
            """
**Formulas**

- PRR = [a/(a+b)] / [c/(c+d)]
- ROR = (a·d)/(b·c)
- ROR 95% CI = exp(log ROR ± 1.96·sqrt(1/a + 1/b + 1/c + 1/d))
- chi-square = N(ad−bc)² / [(a+b)(c+d)(a+c)(b+d)]

**Limits to state in the report**

1. Reports are not rates: there is no denominator of treated patients.
2. Under-reporting: a missing signal is not proof of safety.
3. Stimulated reporting: news and label changes raise counts.
4. Many medicines at once: cancer patients take several drugs.
5. The comparison group contains other cancer drugs, which weakens real signals.
6. Class pooling hides within-class differences (anti-CTLA-4 against anti-PD-1).
7. Thresholds are project choices, not regulatory standards.
8. The API applies the suspect filter to the report, not to one drug row.
            """
        )

    st.write("")
    st.button("Set the inputs  →", type="primary", on_click=goto, args=(PAGES[1],))

# ================================================================ PAGE 2
elif st.session_state.page == "Inputs":
    st.title("Inputs")
    st.caption("These values are fixed before any counting starts. Then you choose the "
               "medicine, the event and the flag rule.")

    st.subheader("Values taken at the start")
    fixed = pd.DataFrame(
        [
            ("Source", "openFDA drug event API (serves the FDA FAERS reports)"),
            ("Period", f"{config.PERIOD_START[:4]}-{config.PERIOD_START[4:6]}-{config.PERIOD_START[6:]} "
                       f"to {config.PERIOD_END[:4]}-{config.PERIOD_END[4:6]}-{config.PERIOD_END[6:]}"),
            ("Suspect drug filter", "Medicine listed as a suspect drug in the report"),
            ("Drug names searched", "Generic name plus all brand names"),
            ("Comparison group", "All other eligible reports in the same period"),
            ("Events", "Fixed MedDRA term list for each of the eight events"),
            ("Counting rule", "One report counts once for each drug-event pair"),
            ("Data collected", totals.get("collected", "n/a")),
        ],
        columns=["Input", "Value"],
    )
    st.dataframe(fixed, width="stretch", hide_index=True)

    st.subheader("Your choices")
    c1, c2 = st.columns(2)
    with c1:
        st.selectbox("Medicine", drugs, key="drug")
        sel_drug = st.session_state.drug
        if sel_drug == data.CLASS:
            st.caption("All seven medicines pooled into one group.")
        else:
            st.caption(f"Brand names searched: {', '.join(config.DRUGS[sel_drug])}")
    with c2:
        st.selectbox("Event", events, key="event")
        sel_event = st.session_state.event
        terms = config.EVENTS[sel_event]
        st.markdown(
            "".join(f'<span class="pill">{t}</span>' for t in terms),
            unsafe_allow_html=True,
        )

    st.markdown("##### Flag rule")
    t1, t2 = st.columns(2)
    t1.slider("Minimum reports (a)", 0, 50, key="min_cases")
    t2.slider("Minimum PRR", 1.0, 6.0, step=0.1, key="min_prr")
    st.caption("The lower 95% bound of the ROR must also be above 1. "
               "These are project choices, not regulatory standards.")

    # Show the input totals so the reader sees what is counted.
    if st.session_state.drug == data.CLASS:
        drug_reports = totals["class_total"]
    else:
        drug_reports = totals["drug_totals"][st.session_state.drug]
    k = st.columns(4)
    k[0].metric("Reports in period", f"{totals['n_total']:,}")
    k[1].metric("Reports with this medicine", f"{drug_reports:,}")
    k[2].metric("Reports with this event", f"{totals['event_totals'][st.session_state.event]:,}")
    k[3].metric("Pairs to score", f"{len(config.DRUGS) * len(config.EVENTS)}")

    st.write("")
    st.info("These inputs are fixed for the next page. Change them here, then open "
            "the visualisation again.")
    st.button("Show visualisation  →", type="primary", on_click=goto, args=(PAGES[2],))

# ================================================================ PAGE 3
else:
    drug = st.session_state.drug
    event = st.session_state.event
    min_cases = st.session_state.min_cases
    min_prr = st.session_state.min_prr

    scored = data.scored_pairs(totals, min_cases, min_prr)
    detail = data.pair_detail(totals, drug, event, min_cases, min_prr)

    st.title("Visualisation")
    st.caption(f"Medicine: **{drug}** · Event: **{event}** · "
               f"Flag rule: a ≥ {min_cases}, PRR ≥ {min_prr}, ROR lower bound > 1")
    disclaimer()

    st.subheader(f"{drug} — {event}")
    cards = [
        ("Reports (a)", f"{detail['a']:,}", "drug and event"),
        ("PRR", f"{detail['prr']:.2f}" if detail["prr"] == detail["prr"] else "n/a",
         "proportional reporting ratio"),
        ("ROR", f"{detail['ror']:.2f}" if detail["ror"] == detail["ror"] else "n/a",
         "reporting odds ratio"),
        ("ROR 95% CI", (f"{detail['ci_low']:.2f}–{detail['ci_high']:.2f}"
                        if detail["ci_low"] == detail["ci_low"] else "unavailable"),
         "lower bound must be > 1"),
        ("Chi-square", f"{detail['chi2']:.1f}" if detail["chi2"] == detail["chi2"] else "n/a",
         "sparse counts give small values"),
    ]
    for col, (label, value, note) in zip(st.columns(5), cards):
        col.markdown(
            f'<div class="card"><div class="label">{label}</div>'
            f'<div class="value">{value}</div><div class="note">{note}</div></div>',
            unsafe_allow_html=True,
        )

    st.write("")
    left, right = st.columns([1.1, 1])
    with left:
        st.markdown("##### The 2×2 table")
        table = pd.DataFrame(
            [[detail["a"], detail["b"]], [detail["c"], detail["d"]]],
            index=[f"Contains {drug}", "Other reports"],
            columns=[f"Reports {event}", "Other events"],
        )
        st.dataframe(table.map(lambda v: f"{int(v):,}"), width="stretch")
        reconciled = detail["a"] + detail["b"] + detail["c"] + detail["d"] == detail["n_total"]
        st.markdown(
            f"{'✅' if reconciled else '❌'} Reconciliation check: "
            f"a + b + c + d = **{detail['a'] + detail['b'] + detail['c'] + detail['d']:,}** "
            f"= eligible reports ({detail['n_total']:,})."
        )
        st.caption(f"b = {detail['drug_total']:,} reports with the medicine, minus a. "
                   f"c = {detail['event_total']:,} reports with the event, minus a.")
    with right:
        st.markdown("##### How to read it")
        st.markdown(
            f"""
- **a** = {detail['a']:,} reports name both the medicine and the event.
- **PRR {detail['prr']:.2f}** means the event is reported about
  {detail['prr']:.1f} times as often in reports for this medicine than in other reports.
- **ROR {detail['ror']:.2f}** compares the odds instead of the proportion.
- The **confidence interval** shows how much the ratio could move with more reports.
  A wide interval means a small count.
- **Flag:** {"this pair meets the flag rule and is marked for review." if detail["flag"]
  else "this pair does not meet the flag rule at the current thresholds."}
            """
        )
        st.caption("Reports, not patients. One patient may send more than one report, "
                   "and many events are never reported at all.")

    st.divider()
    st.subheader("Ranked signals")
    view = scored[scored["drug"] == drug].copy()
    view = view.sort_values(["flag", "prr"], ascending=[False, False])
    show = view[["event", "a", "prr", "ror", "ci_low", "ci_high", "chi2", "flag"]].copy()
    show.columns = ["Event", "Reports (a)", "PRR", "ROR", "ROR low", "ROR high",
                    "Chi-square", "Flagged"]
    show["Flagged"] = show["Flagged"].map({True: "⚠ review", False: "no"})
    st.dataframe(
        show, width="stretch", hide_index=True, height=360,
        column_config={
            "Reports (a)": st.column_config.NumberColumn("Reports (a)", format="%d"),
            "PRR": st.column_config.NumberColumn("PRR", format="%.2f"),
            "ROR": st.column_config.NumberColumn("ROR", format="%.2f"),
            "ROR low": st.column_config.NumberColumn("ROR low", format="%.2f"),
            "ROR high": st.column_config.NumberColumn("ROR high", format="%.2f"),
            "Chi-square": st.column_config.NumberColumn("Chi-square", format="%.1f"),
        },
    )
    st.download_button(
        "Download ranked signals (CSV)",
        view.to_csv(index=False).encode("utf-8"),
        file_name=f"pharmasignal_{drug.replace(' ', '_')}.csv",
        mime="text/csv",
    )

    st.divider()
    st.subheader("Charts")
    st.caption("Each chart has a camera icon at the top right, and a "
               "\"Download chart (PNG)\" button below it.")
    c1, c2 = st.columns(2)
    with c1:
        v = view.sort_values("prr")
        fig = px.bar(
            v, x="prr", y="event", orientation="h",
            color=v["flag"].map({True: "Flagged", False: "Not flagged"}),
            color_discrete_map={"Flagged": ACCENT, "Not flagged": "#5f7bb5"},
            labels={"x": "PRR", "y": "", "color": ""},
            title=f"PRR by event — {drug}",
        )
        fig.update_layout(height=340, margin=dict(l=0, r=10, t=40, b=0),
                          legend=dict(orientation="h", y=-0.15))
        show_chart(c1, fig, "prr_by_event")
    with c2:
        alt = scored[scored["event"] == event].sort_values("prr")
        fig = px.bar(
            alt, x="prr", y="drug", orientation="h",
            color=alt["drug"].eq(data.CLASS).map({True: "Class", False: "Single drug"}),
            color_discrete_map={"Class": BLUE, "Single drug": "#5f7bb5"},
            labels={"x": "PRR", "y": "", "color": ""},
            title=f"PRR for {event}, by medicine",
        )
        fig.update_layout(height=340, margin=dict(l=0, r=10, t=40, b=0),
                          legend=dict(orientation="h", y=-0.15))
        show_chart(c2, fig, "prr_by_medicine")

    st.markdown("##### How wide is the interval?")
    st.caption(f"ROR with its 95% confidence interval for {drug}. If a line crosses 1, "
               "the data cannot tell the ratio apart from no difference. Lime marks "
               "events that meet the flag rule.")
    forest = view.dropna(subset=["ror", "ci_low", "ci_high"]).sort_values("ror")
    if len(forest):
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=forest["ror"], y=forest["event"], mode="markers",
            marker=dict(size=9, color=[ACCENT if f else BLUE for f in forest["flag"]]),
            error_x=dict(type="data", symmetric=False,
                         array=forest["ci_high"] - forest["ror"],
                         arrayminus=forest["ror"] - forest["ci_low"],
                         color="#9fb6e8", thickness=1.6, width=4),
            name="ROR (95% CI)", hovertemplate="%{y}<br>ROR %{x:.2f}<extra></extra>",
        ))
        fig.add_vline(x=1, line_dash="dot", line_color=GREY)
        fig.update_layout(title=f"ROR with 95% CI — {drug}", height=360,
                          margin=dict(l=0, r=10, t=40, b=0),
                          xaxis_title="ROR", yaxis_title="", showlegend=False)
        show_chart(st, fig, "ror_ci")
    else:
        st.info("No ROR intervals can be computed for this medicine.")

    st.markdown("##### Signal map")
    st.caption(f"Each point is one event for {drug}. The x axis is the number of reports "
               f"(a) on a log scale. The dotted lines are the current rule: a ≥ {min_cases} "
               f"and PRR ≥ {min_prr}. Events with zero reports cannot be drawn on a log "
               "scale and are left out here.")
    fig = px.scatter(
        view, x="a", y="prr", size="a",
        color=view["flag"].map({True: "Flagged", False: "Not flagged"}),
        color_discrete_map={"Flagged": ACCENT, "Not flagged": "#5f7bb5"},
        hover_name="event", text="event", size_max=34,
        labels={"a": "Reports (a, log scale)", "prr": "PRR", "color": ""},
        title=f"Reports against PRR — {drug}",
    )
    fig.add_vline(x=max(min_cases, 0.5), line_dash="dot", line_color=GREY)
    fig.add_hline(y=min_prr, line_dash="dot", line_color=GREY)
    fig.update_xaxes(type="log")
    fig.update_traces(textposition="top center", textfont=dict(size=10))
    fig.update_layout(height=380, margin=dict(l=0, r=10, t=40, b=0),
                      legend=dict(orientation="h", y=-0.2))
    show_chart(st, fig, "signal_map")

    st.markdown("##### PRR for every medicine and event")
    st.caption("Colour shows PRR. The last row pools all seven medicines. This map does not "
               "depend on the flag rule. Use it to compare a cell with its row and column.")
    order = drugs + [data.CLASS]
    piv = scored.pivot_table(index="drug", columns="event", values="prr", aggfunc="first")
    piv = piv.reindex(index=[d for d in order if d in piv.index],
                      columns=[e for e in events if e in piv.columns])
    fig = go.Figure(go.Heatmap(
        z=piv.values, x=list(piv.columns), y=list(piv.index),
        text=[[f"{x:.1f}" if x == x else "" for x in row] for row in piv.values],
        texttemplate="%{text}", textfont=dict(size=11, color="#ffffff"),
        colorscale=[[0, "#0b2c82"], [0.5, "#4f8cff"], [1, ACCENT]],
        colorbar=dict(title="PRR"),
        hovertemplate="%{y}<br>%{x}<br>PRR %{z:.2f}<extra></extra>",
    ))
    fig.update_layout(title="PRR across medicines and events", height=470,
                      margin=dict(l=0, r=10, t=40, b=0))
    show_chart(st, fig, "heatmap_prr")

    st.markdown("##### Flagged events by medicine")
    st.caption("How many of the eight events meet the current flag rule for each medicine. "
               "Change the flag rule on the Inputs page and this chart moves with it.")
    single = scored[scored["drug"] != data.CLASS]
    counts = single.groupby("drug")["flag"].agg(flagged="sum", total="count").reset_index()
    counts["not_flagged"] = counts["total"] - counts["flagged"]
    counts = counts.sort_values("flagged")
    fig = go.Figure()
    fig.add_bar(y=counts["drug"], x=counts["flagged"], name="Flagged",
                marker_color=ACCENT, orientation="h")
    fig.add_bar(y=counts["drug"], x=counts["not_flagged"], name="Not flagged",
                marker_color="#33518f", orientation="h")
    fig.update_layout(barmode="stack", title="Events flagged per medicine", height=340,
                      margin=dict(l=0, r=10, t=40, b=0),
                      xaxis_title=f"Events (out of {len(config.EVENTS)})",
                      legend=dict(orientation="h", y=-0.2))
    show_chart(st, fig, "flags_by_medicine")

    st.subheader("Reporting trend by year")
    st.caption("All seven medicines pooled. A spike can follow a publication or a label "
               "change, so read the trend with the news of that year. The last year is "
               "partial because the data was collected in December 2026.")
    trends = get_table("trends")
    fig = px.line(
        trends, x="year", y="count", color="event", markers=True,
        labels={"year": "Year", "count": "Reports", "event": ""},
    )
    fig.update_layout(height=400, margin=dict(l=0, r=10, t=10, b=0),
                      legend=dict(orientation="h", y=-0.2))
    show_chart(st, fig, "trend_by_event")

    sel = trends[trends["event"] == event]
    fig2 = go.Figure()
    fig2.add_bar(x=sel["year"], y=sel["count"], name=f"{event} reports", marker_color=BLUE)
    fig2.add_scatter(x=sel["year"], y=sel["all_reports"], name="All suspect-drug reports",
                     mode="lines+markers", line=dict(color=GREY, dash="dot"), yaxis="y2")
    fig2.update_layout(
        title=f"{event} against all reports in the same year",
        height=360, margin=dict(l=0, r=10, t=40, b=0),
        yaxis=dict(title=f"{event} reports"),
        yaxis2=dict(title="All reports", overlaying="y", side="right", showgrid=False),
        legend=dict(orientation="h", y=-0.2),
    )
    show_chart(st, fig2, "event_vs_all_reports")

    st.subheader("Who is in the reports")
    st.caption("Class-level profile of the selected event. Unknown age and unknown sex are "
               "left out, so the bars do not add up to the total.")
    demos = get_table("demographics")
    sel = demos[demos["event"] == event]
    for col, dim in zip(st.columns(3), ["Age group", "Sex", "Seriousness"]):
        d = sel[sel["dimension"] == dim]
        fig = px.bar(d, x="value", y="count", labels={"value": "", "count": "Reports"},
                     title=dim, color_discrete_sequence=[BLUE])
        fig.update_layout(height=300, margin=dict(l=0, r=10, t=40, b=0), showlegend=False)
        show_chart(col, fig, "demo_" + dim.lower().replace(" ", "_"))
    st.info("A report with several events, medicines or outcomes counts in each category. "
            "These bars describe reporting, not how common the event is in patients.")

    st.divider()
    st.button("← Back to inputs", on_click=goto, args=(PAGES[1],))
