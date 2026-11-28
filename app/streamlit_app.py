"""Entry point dashboard replay ParkWise."""
from pathlib import Path
import sys

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import analytics, overview, performance, recommendations
from app.ui import style

st.set_page_config(page_title="ParkWise · Replay Birmingham", page_icon="🅿️",layout="wide")
style()
pages = {"Ringkasan":overview.show,"Prediksi & Rekomendasi":recommendations.show,
         "Analitik Data":analytics.show,"Evaluasi Model":performance.show}
with st.sidebar:
    st.html('<div class="pw-brand"><span class="pw-mark">P</span>ParkWise</div>')
    selected = st.radio("Navigasi",pages, key="page")
    st.divider()
    st.markdown("**Replay historis**")
    st.caption("Birmingham, Inggris · 2016\n\nSimulasi dari data arsip dengan waktu lokal Birmingham.")
try:
    pages[selected]()
except FileNotFoundError as error:
    name = Path(error.filename).name if error.filename else "data"
    st.error(f"File lokal {name} belum tersedia. Pulihkan file dari paket fase 2, lalu muat ulang aplikasi.")
except (ValueError, KeyError, IndexError, OSError, EOFError, ImportError) as error:
    st.error(f"Pilihan atau artefak lokal tidak dapat diproses. Periksa filter serta versi bundle fase 2. Detail: {error}")
