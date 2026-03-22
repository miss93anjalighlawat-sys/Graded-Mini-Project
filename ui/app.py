# -----------------------------------------------
# Main Streamlit App
# Part A + Part B UI
# Author: Anjali Singh
# -----------------------------------------------

import streamlit as st
import sys
import os

# so Python can find part_a and part_b folders
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ui import library_ui, analysis_ui

# seed library data when app starts
from part_a.library import seed_data
seed_data()

# --- Page Config ---
st.set_page_config(
    page_title = "Mini Project",
    page_icon  = "📚",
    layout     = "wide"
)

# --- Sidebar Navigation ---
st.sidebar.title("📚 Mini Project")
st.sidebar.markdown("IIT Madras Pravartak")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Go to",
    ["🏠 Home", "📖 Part A - Library System", "🛒 Part B - Retail Analysis"]
)

# --- Load the right page ---
if page == "🏠 Home":
    st.title("Week 4 Graded Mini Project")
    st.markdown("### IIT Madras Pravartak | Agentic AI Certification")
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.info("📖 **Part A** — City Library Management System")
    with col2:
        st.success("🛒 **Part B** — Retail Transaction Insights")

elif page == "📖 Part A - Library System":
    library_ui.show()

elif page == "🛒 Part B - Retail Analysis":
    analysis_ui.main()
