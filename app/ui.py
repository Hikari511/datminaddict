"""Komponen visual dan format angka bersama."""
from html import escape

import streamlit as st

TEAL = "#0D9488"
NAVY = "#163C54"
GOLD = "#A05B08"
DAYS = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
MONTHS = ["Jan","Feb","Mar","Apr","Mei","Jun","Jul","Agu","Sep","Okt","Nov","Des"]


def number(value, digits=0):
    return f"{value:,.{digits}f}".translate(str.maketrans(",.", ".,"))


def date_id(value):
    return f"{value.day} {MONTHS[value.month - 1]} {value.year}"


def style():
    st.html("""<style>
    .pw-brand {display:flex;align-items:center;gap:.8rem;font:700 1.6rem/1.2 system-ui;color:#163C54;letter-spacing:-.06rem;margin-bottom:1rem}
    .pw-mark {display:grid;place-items:center;background:#163C54;border:3px solid #0D9488;border-radius:.6rem;width:2.45rem;height:2.45rem;color:white;font-size:1.6rem}
    .pw-hero {position:relative;isolation:isolate;overflow:hidden;background:#163C54;color:white;padding:clamp(1.4rem,4vw,2.8rem);border-radius:1.25rem;margin-bottom:.25rem}
    .pw-hero h1 {color:white;font:700 clamp(2rem,4.5vw,3.6rem)/1.12 system-ui;letter-spacing:-.06em;margin:.25rem 0;padding:.55rem 0}
    .st-key-page [role=radiogroup] label {padding:.6rem .75rem;border-radius:.5rem;margin:0;cursor:pointer}
    .st-key-page [role=radiogroup] label:has(input:checked) {background:#e1f1ed;color:#12473f;font-weight:600}
    .pw-hero p {color:#d7eeee;max-width:39rem;margin:0;font-size:1.02rem}
    .pw-kicker {font:650 .85rem/1.3 system-ui;color:#a0e8db;letter-spacing:.05em}
    .pw-hero::after {content:"";position:absolute;z-index:-1;right:-3rem;top:-6rem;width:37%;height:24rem;transform:rotate(-28deg);opacity:.45;background:repeating-linear-gradient(90deg,transparent 0 38px,#4b8991 38px 40px,transparent 40px 46px,#4b8991 46px 48px,transparent 48px 86px),repeating-linear-gradient(0deg,transparent 0 67px,#4b8991 67px 69px,transparent 69px 75px,#4b8991 75px 77px,transparent 77px 130px)}
    @media(max-width:700px){.pw-hero::after{opacity:.14}.pw-hero p{font-size:1rem}}
    </style>""")


def hero(kicker, title, subtitle):
    st.html(f'<div class="pw-hero"><span class="pw-kicker">{escape(kicker)}</span>'
            f'<h1>{escape(title)}</h1><p>{escape(subtitle)}</p></div>')


def metrics(items):
    for col, (label, value) in zip(st.columns(len(items)), items):
        col.metric(label, value, border=True)


def plot(fig, height=320):
    fig.update_layout(height=height, margin=dict(l=65, r=22, t=38, b=58),
                      font=dict(family="Arial, sans-serif", size=13, color=NAVY),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0),
                      separators=",.", colorway=[TEAL, NAVY, GOLD, "#64748b"])
    fig.update_yaxes(gridcolor="#dce8e6", automargin=True)
    fig.update_xaxes(automargin=True)
    st.plotly_chart(fig, theme=None, width="stretch", config={"displayModeBar":False,"scrollZoom":False})
