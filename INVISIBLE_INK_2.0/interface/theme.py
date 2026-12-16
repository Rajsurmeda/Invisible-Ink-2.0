"""Design system for Invisible Ink 2.0: tokens, CSS and small HTML components.

Palette: obsidian / charcoal surfaces with an ember-orange accent, mint for
"secure / ok", amber for caution, rose for "stego / danger".
Type: Sora (headings, numbers), Plus Jakarta Sans (interface), JetBrains Mono (hashes, code).
Fonts are bundled in /static/fonts, so the app looks identical without internet.
"""
from __future__ import annotations

import html

import streamlit as st

TOKENS = {
    "obsidian": "#0d0a08", "charcoal": "#17120f", "raised": "#211a15", "line": "rgba(255,232,214,0.09)",
    "cream": "#f6efe7", "muted": "#a99b8c", "faint": "#6f6358",
    "ember": "#ff6a2b", "ember2": "#ff9a55", "mint": "#5fe3a1", "amber": "#f7b84b", "rose": "#ff5d6c",
}

CSS = """
<style>
@font-face {font-family: 'Sora'; src: url('/app/static/fonts/sora-latin-wght-normal.woff2') format('woff2'); font-weight: 100 800; font-display: swap;}
@font-face {font-family: 'Plus Jakarta Sans'; src: url('/app/static/fonts/plus-jakarta-sans-latin-wght-normal.woff2') format('woff2'); font-weight: 200 800; font-display: swap;}
@font-face {font-family: 'JetBrains Mono'; src: url('/app/static/fonts/jetbrains-mono-latin-400-normal.woff2') format('woff2'); font-weight: 400; font-display: swap;}
@font-face {font-family: 'JetBrains Mono'; src: url('/app/static/fonts/jetbrains-mono-latin-500-normal.woff2') format('woff2'); font-weight: 500; font-display: swap;}

:root {
  --obsidian:#0d0a08; --charcoal:#17120f; --raised:#211a15; --line:rgba(255,232,214,.09); --line-strong:rgba(255,232,214,.16);
  --cream:#f6efe7; --muted:#a99b8c; --faint:#6f6358;
  --ember:#ff6a2b; --ember2:#ff9a55; --mint:#5fe3a1; --amber:#f7b84b; --rose:#ff5d6c;
  --r-lg:22px; --r-md:14px; --r-sm:10px;
  --display:'Sora','Segoe UI',system-ui,sans-serif; --ui:'Plus Jakarta Sans','Segoe UI',system-ui,sans-serif; --mono:'JetBrains Mono',Consolas,monospace;
}

/* ---------- page canvas ---------- */
[data-testid="stApp"], .stApp {
  background:
    radial-gradient(1100px 620px at 88% -12%, rgba(255,106,43,.17), transparent 62%),
    radial-gradient(900px 520px at -8% 38%, rgba(255,154,85,.07), transparent 58%),
    var(--obsidian) !important;
  background-attachment: fixed !important;
  font-family: var(--ui);
  color: var(--cream);
}
[data-testid="stHeader"] {background: transparent !important;}
[data-testid="stDecoration"], footer, [data-testid="stStatusWidget"] {display: none !important;}
.block-container {padding: 2.2rem 2.6rem 4rem !important; max-width: 1240px !important;}
html, body, p, li, label, span, div {font-family: var(--ui);}
p, li {color: #e6dccf; line-height: 1.62; font-size: .95rem;}
h1, h2, h3, h4 {font-family: var(--display) !important; letter-spacing: -.02em; color: var(--cream);}
h2 {font-size: 1.35rem !important; font-weight: 650 !important;}
h3 {font-size: 1.1rem !important; font-weight: 620 !important;}
code, pre, [data-testid="stCode"] * {font-family: var(--mono) !important; font-size: .8rem !important;}
[data-testid="stCode"], pre {background: #120d0a !important; border: 1px solid var(--line); border-radius: var(--r-md) !important;}
a {color: var(--ember2) !important;}
hr {border-color: var(--line) !important; margin: 1.6rem 0 !important;}
[data-testid="stCaptionContainer"] p, small {color: var(--muted) !important; font-size: .82rem !important;}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {background: linear-gradient(180deg, #120d0a 0%, #0f0b09 100%) !important; border-right: 1px solid var(--line);}
[data-testid="stSidebar"] > div:first-child {padding-top: .6rem;}
[data-testid="stSidebarHeader"] {display: none;}
[data-testid="stSidebarUserContent"] {padding: 1.4rem 1rem 1.4rem !important;}
.ii-brand {display:flex; align-items:center; gap:12px; padding: 4px 8px 18px;}
.ii-brand-mark {width:40px; height:40px; border-radius:12px; display:grid; place-items:center;
  background: linear-gradient(145deg, #ff8a47, #e8501a); box-shadow: 0 8px 24px rgba(255,106,43,.35), inset 0 1px 0 rgba(255,255,255,.35);}
.ii-brand-name {font-family: var(--display); font-weight: 700; font-size: 1.08rem; letter-spacing: -.01em; color: var(--cream); line-height: 1.1;}
.ii-brand-sub {font-size: .72rem; color: var(--muted); margin-top: 2px;}
.ii-nav-group {font-size: .74rem; font-weight: 600; color: var(--faint); letter-spacing: .02em; margin: 18px 10px 6px;}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap: .15rem !important;}
[data-testid="stSidebar"] .stButton, [data-testid="stSidebar"] [data-testid="stButton"] {width: 100% !important; margin: 0;}
[data-testid="stSidebar"] .stButton button {
  width: 100%; justify-content: flex-start; gap: 10px; padding: .55rem .8rem; border-radius: 12px; min-height: 0;
  background: transparent; border: 1px solid transparent; color: var(--muted); font-weight: 560; font-size: .9rem; box-shadow: none;
  transition: background .15s, color .15s, border-color .15s;}
[data-testid="stSidebar"] .stButton button:hover {background: rgba(255,232,214,.05); color: var(--cream); border-color: var(--line);}
[data-testid="stSidebar"] .stButton button p {color: inherit !important; font-size: .9rem; margin: 0; text-align: left;}
[data-testid="stSidebar"] .stButton button > div {width: 100%; justify-content: flex-start; text-align: left;}
[data-testid="stSidebar"] .stButton button {padding: .5rem .8rem !important; border-radius: 12px !important;}
[data-testid="stSidebar"] .stButton button[kind="primary"], [data-testid="stSidebar"] [data-testid="stBaseButton-primary"] {
  background: linear-gradient(90deg, rgba(255,106,43,.22), rgba(255,106,43,.06)); border-color: rgba(255,106,43,.42);
  color: var(--cream); box-shadow: inset 3px 0 0 var(--ember);}
.ii-side-foot {margin: 22px 6px 0; padding: 12px 14px; border-radius: var(--r-md); background: rgba(95,227,161,.06); border: 1px solid rgba(95,227,161,.18);
  font-size: .78rem; color: #cfeedd; line-height: 1.5;}
.ii-side-foot b {color: var(--mint); font-weight: 650;}

/* ---------- page header ---------- */
.ii-head {display:flex; align-items:flex-end; justify-content:space-between; gap:24px; margin: 4px 0 26px; flex-wrap: wrap;}
.ii-head h1 {font-size: 2.15rem !important; font-weight: 680 !important; margin: 0; line-height: 1.12; padding: 0;}
.ii-head p {margin: 8px 0 0; color: var(--muted); max-width: 640px; font-size: .98rem;}
.ii-chips {display:flex; gap:8px; flex-wrap: wrap;}
.ii-chip {display:inline-flex; align-items:center; gap:7px; padding: 6px 12px; border-radius: 999px; font-size: .78rem; font-weight: 600;
  background: rgba(255,232,214,.05); border: 1px solid var(--line); color: #d9cdbf;}
.ii-chip i {width:7px; height:7px; border-radius:50%; background: var(--faint); display:inline-block;}
.ii-chip.mint {color:#bdf3d8; border-color: rgba(95,227,161,.28); background: rgba(95,227,161,.07);} .ii-chip.mint i {background: var(--mint); box-shadow: 0 0 8px var(--mint);}
.ii-chip.ember {color:#ffd2b8; border-color: rgba(255,106,43,.34); background: rgba(255,106,43,.09);} .ii-chip.ember i {background: var(--ember);}
.ii-chip.amber {color:#fde3b0; border-color: rgba(247,184,75,.3); background: rgba(247,184,75,.08);} .ii-chip.amber i {background: var(--amber);}
.ii-chip.rose {color:#ffc9ce; border-color: rgba(255,93,108,.32); background: rgba(255,93,108,.08);} .ii-chip.rose i {background: var(--rose);}

/* ---------- cards (bordered containers + html cards) ---------- */
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"]):not(:has([data-testid="stSidebarUserContent"])) {border-radius: var(--r-lg);}
div[data-testid="stVerticalBlockBorderWrapper"][class*="st-"], div[data-testid="stVerticalBlockBorderWrapper"] {border-color: var(--line) !important;}
.ii-card {background: linear-gradient(160deg, rgba(255,232,214,.055), rgba(255,232,214,.02)); border: 1px solid var(--line); border-radius: var(--r-lg);
  padding: 22px 24px; margin-bottom: 14px; backdrop-filter: blur(10px);}
.ii-card h4 {margin: 0 0 6px; font-size: 1.02rem; font-weight: 640;}
.ii-card p {margin: 0; color: var(--muted); font-size: .9rem;}
.ii-card-title {font-family: var(--display); font-size: 1rem; font-weight: 640; color: var(--cream); margin: 0 0 14px;}

.ii-step {display:flex; align-items:center; gap: 12px; margin: 2px 0 14px;}
.ii-step-n {width: 28px; height: 28px; border-radius: 50%; display:grid; place-items:center; font-family: var(--display); font-weight: 700; font-size: .82rem;
  color: #1a0d05; background: linear-gradient(145deg, var(--ember2), var(--ember)); flex: none;}
.ii-step-t {font-family: var(--display); font-weight: 640; font-size: 1.02rem; color: var(--cream); line-height: 1.2;}
.ii-step-h {font-size: .8rem; color: var(--muted); margin-top: 2px;}

.ii-tile {background: rgba(255,232,214,.04); border: 1px solid var(--line); border-radius: var(--r-md); padding: 16px 18px;}
.ii-tile .lbl {font-size: .8rem; color: var(--muted); font-weight: 560;}
.ii-tile .val {font-family: var(--display); font-size: 1.9rem; font-weight: 680; letter-spacing: -.03em; line-height: 1.15; margin-top: 4px; color: var(--cream);}
.ii-tile .sub {font-size: .78rem; color: var(--faint); margin-top: 4px;}
.ii-tile.ember {background: linear-gradient(150deg, #ff7a3c, #e2501b); border-color: rgba(255,255,255,.18); box-shadow: 0 14px 34px rgba(255,106,43,.28);}
.ii-tile.ember .lbl, .ii-tile.ember .sub {color: rgba(255,240,230,.85);} .ii-tile.ember .val {color: #fff;}
.ii-tile.mint .val {color: var(--mint);} .ii-tile.rose .val {color: var(--rose);} .ii-tile.amber .val {color: var(--amber);}

.ii-status {display:flex; align-items:center; justify-content: space-between; padding: 11px 0; border-bottom: 1px solid var(--line); font-size: .9rem;}
.ii-status:last-child {border-bottom: 0;}
.ii-status .nm {color: var(--cream); font-weight: 560;} .ii-status .ds {color: var(--faint); font-size: .76rem; margin-top: 1px;}

.ii-empty {text-align: center; padding: 30px 18px; border: 1.5px dashed var(--line-strong); border-radius: var(--r-lg); background: rgba(255,232,214,.02);}
.ii-empty .t {font-family: var(--display); font-weight: 620; font-size: 1.02rem; margin-bottom: 6px;}
.ii-empty .d {color: var(--muted); font-size: .88rem; max-width: 420px; margin: 0 auto;}

.ii-note {border-radius: 14px; padding: 12px 16px; font-size: .88rem; line-height: 1.55; color: #e7dccf; background: rgba(255,106,43,.07);
  border: 1px solid rgba(255,106,43,.22); box-shadow: inset 3px 0 0 var(--ember); margin: 6px 0 4px;}
.ii-note b {color: #fff;}
.st-key-model_rf, .st-key-model_cnn {min-height: 340px;}

/* flow (message journey) */
.ii-flow {display:flex; align-items:stretch; gap: 0; margin-top: 6px;}
.ii-flow .node {flex:1; background: rgba(255,232,214,.04); border: 1px solid var(--line); border-radius: var(--r-md); padding: 14px 14px 13px; position: relative;}
.ii-flow .node b {display:block; font-family: var(--display); font-size: .92rem; font-weight: 640; color: var(--cream);}
.ii-flow .node span {display:block; font-size: .76rem; color: var(--muted); margin-top: 4px; line-height: 1.45;}
.ii-flow .node .ix {font-family: var(--mono); font-size: .72rem; color: var(--ember2); margin-bottom: 8px; display:block;}
.ii-flow .link {flex: 0 0 26px; display:grid; place-items:center; color: var(--ember);}
.ii-flow .node.last {border-color: rgba(255,106,43,.4); background: linear-gradient(160deg, rgba(255,106,43,.14), rgba(255,106,43,.03));}

/* gauge ring */
.ii-ring {--p: 50; --c: var(--ember); width: 132px; height: 132px; border-radius: 50%; display:grid; place-items:center; margin: 0 auto;
  background: conic-gradient(var(--c) calc(var(--p) * 1%), rgba(255,232,214,.09) 0);}
.ii-ring > div {width: 104px; height: 104px; border-radius: 50%; background: #1a1411; display:grid; place-items:center; text-align:center;}
.ii-ring b {font-family: var(--display); font-size: 1.55rem; font-weight: 680; line-height: 1; display:block;}
.ii-ring span {font-size: .7rem; color: var(--muted); display:block; margin-top: 4px;}
.ii-verdict {text-align:center; margin-top: 14px; font-family: var(--display); font-weight: 650; font-size: 1.12rem;}
.ii-verdict.rose {color: var(--rose);} .ii-verdict.mint {color: var(--mint);}
.ii-model {font-size: .8rem; color: var(--muted); text-align:center; margin-bottom: 14px; font-weight: 600;}

.ii-hash {font-family: var(--mono); font-size: .76rem; color: #e8d9c8; background: #120d0a; border: 1px solid var(--line); border-radius: 10px; padding: 10px 12px; word-break: break-all; margin: 4px 0 8px;}
.ii-hash em {font-style: normal; color: var(--faint); display:block; font-family: var(--ui); font-size: .72rem; margin-bottom: 3px;}

/* ---------- hero ---------- */
.st-key-hero {background: linear-gradient(135deg, rgba(255,106,43,.20) 0%, rgba(255,106,43,.05) 42%, rgba(255,232,214,.03) 100%) !important;
  border: 1px solid rgba(255,140,80,.30) !important; border-radius: 28px !important; padding: 14px 14px 10px 22px !important; overflow: hidden;
  box-shadow: 0 30px 80px rgba(0,0,0,.45);}
.ii-hero-title {font-family: var(--display); font-weight: 700; font-size: 2.55rem; line-height: 1.08; letter-spacing: -.035em; margin: 12px 0 14px; color: #fff;}
.ii-hero-text {color: #e4d3c2; font-size: 1rem; max-width: 460px; margin-bottom: 20px;}
@keyframes ii-reveal {from {opacity: 0; transform: translateY(4px);} to {opacity: 1; transform: none;}}
.ii-loupe .bit {opacity: 0; animation: ii-reveal .5s ease forwards;}
@media (prefers-reduced-motion: reduce) {.ii-loupe .bit {animation: none; opacity: 1;}}

/* ---------- widgets ---------- */
[data-testid="stMetric"] {background: rgba(255,232,214,.04); border: 1px solid var(--line); border-radius: var(--r-md); padding: 14px 16px;}
[data-testid="stMetricLabel"] p {color: var(--muted) !important; font-size: .8rem !important; font-weight: 560;}
[data-testid="stMetricValue"] {font-family: var(--display) !important; font-weight: 680 !important; letter-spacing: -.02em;}

.stButton button, .stDownloadButton button, [data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-primary"] {
  border-radius: 999px; font-weight: 640; font-size: .9rem; padding: .55rem 1.3rem; transition: transform .12s, box-shadow .15s, border-color .15s, background .15s;}
[data-testid="stMain"] [data-testid="stBaseButton-primary"], [data-testid="stMain"] .stButton button[kind="primary"] {
  background: linear-gradient(180deg, #ff8447, #f0581f) !important; border: 1px solid rgba(255,255,255,.22) !important; color: #fff !important;
  box-shadow: 0 10px 26px rgba(255,106,43,.32), inset 0 1px 0 rgba(255,255,255,.28);}
[data-testid="stMain"] [data-testid="stBaseButton-primary"]:hover {transform: translateY(-1px); box-shadow: 0 14px 32px rgba(255,106,43,.42), inset 0 1px 0 rgba(255,255,255,.3);}
[data-testid="stMain"] [data-testid="stBaseButton-secondary"], [data-testid="stMain"] .stDownloadButton button {
  background: rgba(255,232,214,.05) !important; border: 1px solid var(--line-strong) !important; color: var(--cream) !important;}
[data-testid="stMain"] [data-testid="stBaseButton-secondary"]:hover, [data-testid="stMain"] .stDownloadButton button:hover {
  border-color: rgba(255,106,43,.6) !important; background: rgba(255,106,43,.09) !important;}
[data-testid="stMain"] button:disabled {opacity: .45;}

[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div, [data-baseweb="base-input"] {
  background: #130e0b !important; border-radius: 12px !important; border-color: var(--line-strong) !important;}
[data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within, [data-baseweb="select"] > div:focus-within {
  border-color: var(--ember) !important; box-shadow: 0 0 0 3px rgba(255,106,43,.18) !important;}
input, textarea {color: var(--cream) !important; font-family: var(--ui) !important;}
[data-testid="stWidgetLabel"] p, label p {color: #d8ccbd !important; font-weight: 560; font-size: .86rem !important;}

[data-testid="stFileUploaderDropzone"] {background: rgba(255,106,43,.04); border: 1.6px dashed rgba(255,106,43,.42); border-radius: 18px; padding: 22px;}
[data-testid="stFileUploaderDropzone"]:hover {background: rgba(255,106,43,.09); border-color: var(--ember);}
[data-testid="stFileUploaderDropzone"] small {color: var(--muted) !important;}
[data-testid="stFileUploaderFile"] {background: rgba(255,232,214,.04); border-radius: 12px; padding: 4px 8px;}

[data-testid="stAlert"] {border-radius: 14px; border: 1px solid var(--line-strong); background: rgba(255,232,214,.05) !important;}
[data-testid="stAlert"] p {color: #eadfd2 !important;}
[data-testid="stAlertContainer"] {border-radius: 14px;}
[data-testid="stExpander"] {border: 1px solid var(--line) !important; border-radius: var(--r-md) !important; background: rgba(255,232,214,.025);}
[data-testid="stExpander"] summary {font-weight: 600;}
[data-testid="stProgress"] > div > div {background: rgba(255,232,214,.09) !important; border-radius: 999px;}
[data-testid="stProgress"] > div > div > div {background: linear-gradient(90deg, var(--ember), var(--ember2)) !important; border-radius: 999px;}
[data-testid="stDataFrame"] {border: 1px solid var(--line); border-radius: var(--r-md); overflow: hidden;}
[data-testid="stImage"] img {border-radius: 16px; border: 1px solid var(--line);}
[data-testid="stSpinner"] p {color: var(--muted);}
:focus-visible {outline: 2px solid var(--ember2) !important; outline-offset: 2px;}
@media (max-width: 900px) {.block-container {padding: 1.2rem 1rem 3rem !important;} .ii-hero-title {font-size: 1.9rem;} .ii-flow {flex-direction: column;} .ii-flow .link {transform: rotate(90deg); padding: 4px 0;}}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


# ------------------------------------------------------------------ components
def _e(text: str) -> str:
    return html.escape(str(text))


def logo_mark(size: int = 22) -> str:
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">'
            '<rect x="4.5" y="10.5" width="15" height="10" rx="3"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/><circle cx="12" cy="15.5" r="1.3" fill="#fff" stroke="none"/></svg>')


def brand(name: str, subtitle: str) -> str:
    return (f'<div class="ii-brand"><div class="ii-brand-mark">{logo_mark()}</div>'
            f'<div><div class="ii-brand-name">{_e(name)}</div><div class="ii-brand-sub">{_e(subtitle)}</div></div></div>')


def chip(text: str, tone: str = "") -> str:
    return f'<span class="ii-chip {tone}"><i></i>{_e(text)}</span>'


def page_header(title: str, subtitle: str, chips: list[tuple[str, str]] | None = None) -> None:
    chip_html = "".join(chip(t, tone) for t, tone in (chips or []))
    st.markdown(f'<div class="ii-head"><div><h1>{_e(title)}</h1><p>{_e(subtitle)}</p></div><div class="ii-chips">{chip_html}</div></div>',
                unsafe_allow_html=True)


def step_head(number: int, title: str, hint: str = "") -> None:
    hint_html = f'<div class="ii-step-h">{_e(hint)}</div>' if hint else ""
    st.markdown(f'<div class="ii-step"><div class="ii-step-n">{number}</div><div><div class="ii-step-t">{_e(title)}</div>{hint_html}</div></div>',
                unsafe_allow_html=True)


def card_title(text: str) -> None:
    st.markdown(f'<div class="ii-card-title">{_e(text)}</div>', unsafe_allow_html=True)


def tile(label: str, value: str, sub: str = "", tone: str = "") -> str:
    sub_html = f'<div class="sub">{_e(sub)}</div>' if sub else ""
    return f'<div class="ii-tile {tone}"><div class="lbl">{_e(label)}</div><div class="val">{_e(value)}</div>{sub_html}</div>'


def status_row(name: str, detail: str, text: str, tone: str) -> str:
    return (f'<div class="ii-status"><div><div class="nm">{_e(name)}</div><div class="ds">{_e(detail)}</div></div>{chip(text, tone)}</div>')


def note(text: str) -> None:
    """Neutral informational note (static HTML text only)."""
    st.markdown(f'<div class="ii-note">{text}</div>', unsafe_allow_html=True)


def score_tone(f1: float) -> str:
    """Colour for a measured F1 value: mint at or above the 0.80 target, amber from 0.60, rose below."""
    return "mint" if f1 >= 0.80 else ("amber" if f1 >= 0.60 else "rose")


def empty_state(title: str, text: str) -> None:
    st.markdown(f'<div class="ii-empty"><div class="t">{_e(title)}</div><div class="d">{_e(text)}</div></div>', unsafe_allow_html=True)


def ring(percent: float, label: str, tone: str = "ember") -> str:
    color = {"ember": "var(--ember)", "mint": "var(--mint)", "rose": "var(--rose)"}[tone]
    p = max(0, min(100, round(percent)))
    return f'<div class="ii-ring" style="--p:{p};--c:{color}"><div><div><b>{p}%</b><span>{_e(label)}</span></div></div></div>'


def hash_block(label: str, value: str) -> str:
    return f'<div class="ii-hash"><em>{_e(label)}</em>{_e(value)}</div>'


def flow(steps: list[tuple[str, str, str]]) -> str:
    arrow = ('<div class="link"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" '
             'stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></div>')
    parts = []
    for i, (code, title, text) in enumerate(steps):
        last = " last" if i == len(steps) - 1 else ""
        parts.append(f'<div class="node{last}"><span class="ix">{_e(code)}</span><b>{_e(title)}</b><span>{_e(text)}</span></div>')
    return '<div class="ii-flow">' + arrow.join(parts) + '</div>'


def loupe_visual() -> str:
    """Illustration: a photo seen through a loupe that reveals colour values whose last bit (ember) carries the secret."""
    rows = ["10110010", "01101001", "11010100", "10011101", "01110010", "11001010"]
    cells = []
    for r, row in enumerate(rows):
        for c, bit in enumerate(row):
            x, y = 160 + c * 17, 107 + r * 19
            last = c == 7
            fill = "#ff8a4a" if last else "#c9b8a6"
            weight = "600" if last else "400"
            delay = round((r * 8 + c) * 0.018 + 0.2, 2)
            cells.append(f'<text class="bit" x="{x}" y="{y}" fill="{fill}" font-weight="{weight}" style="animation-delay:{delay}s">{bit}</text>')
    glow = ''.join(f'<rect x="{157 + 7 * 17}" y="{94 + r * 19}" width="15" height="17" rx="4" fill="#ff6a2b" opacity=".16"/>' for r in range(len(rows)))
    return (
        '<svg class="ii-loupe" viewBox="0 0 400 300" width="100%" role="img" aria-label="A photograph magnified to show the colour values behind its pixels">'
        '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a1740"/><stop offset=".55" stop-color="#d9552b"/><stop offset="1" stop-color="#ffc58a"/></linearGradient>'
        '<clipPath id="lens"><circle cx="228" cy="150" r="104"/></clipPath><clipPath id="photo"><rect x="14" y="26" width="372" height="248" rx="22"/></clipPath></defs>'
        '<g clip-path="url(#photo)"><rect x="14" y="26" width="372" height="248" fill="url(#sky)"/><circle cx="96" cy="108" r="30" fill="#ffe3b8" opacity=".9"/>'
        '<path d="M14 230 L90 168 L150 214 L222 150 L300 220 L386 176 L386 274 L14 274Z" fill="#1a0f1c" opacity=".92"/>'
        '<path d="M14 252 L110 204 L190 246 L280 200 L386 250 L386 274 L14 274Z" fill="#0d0710"/></g>'
        '<circle cx="228" cy="150" r="104" fill="#120d0a" opacity=".93"/>'
        f'<g clip-path="url(#lens)" font-family="JetBrains Mono, Consolas, monospace" font-size="13">{glow}{"".join(cells)}</g>'
        '<circle cx="228" cy="150" r="104" fill="none" stroke="#ff8a4a" stroke-width="5"/>'
        '<circle cx="228" cy="150" r="111" fill="none" stroke="#ff6a2b" stroke-opacity=".25" stroke-width="8"/>'
        '<path d="M303 225 L352 274" stroke="#ff8a4a" stroke-width="12" stroke-linecap="round"/></svg>'
    )
