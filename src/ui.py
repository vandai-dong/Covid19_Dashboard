"""Cross-page UI state: the sidebar date range lives in ``st.session_state`` so every page shares it."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from src.data_loader import load_hospital, load_us

CASE_KEY = "case_date_range"
HOSPITAL_KEY = "hospital_date_range"


def bounds() -> tuple[pd.Timestamp, pd.Timestamp]:
    us, hos = load_us(), load_hospital()
    return min(us["date"].min(), hos["date"].min()), max(us["date"].max(), hos["date"].max())


def sidebar_date_range() -> None:
    """Render the shared date filter. Call once from the entry script."""
    us = load_us()
    hos = load_hospital()
    case_lo, case_hi = us["date"].min(), us["date"].max()
    hos_lo, hos_hi = hos["admission_date"].min(), hos["date"].max()
    st.sidebar.header("Filters")
    st.sidebar.date_input(
        "Case and death date range",
        value=(case_lo.date(), case_hi.date()),
        min_value=case_lo.date(), max_value=case_hi.date(), key=CASE_KEY,
        help="Applies to Trends and Regions.",
    )
    st.sidebar.date_input(
        "Hospital date range",
        value=(hos_lo.date(), hos_hi.date()),
        min_value=hos_lo.date(), max_value=hos_hi.date(), key=HOSPITAL_KEY,
        help="Applies to Hospitals.",
    )
    st.sidebar.caption("Overview and Map use their own dates. Music uses a fixed analysis window.")


def get_date_range(dataset: str = "case") -> tuple[pd.Timestamp, pd.Timestamp]:
    """Current (start, end). While the user has picked only one end of the range, stop the page."""
    if dataset == "case":
        df, column, key = load_us(), "date", CASE_KEY
        fallback = (df[column].min().date(), df[column].max().date())
    elif dataset == "hospital":
        df, key = load_hospital(), HOSPITAL_KEY
        fallback = (df["admission_date"].min().date(), df["date"].max().date())
    else:
        raise ValueError(f"Unknown dataset: {dataset}")
    value = st.session_state.get(key, fallback)
    if not isinstance(value, (tuple, list)) or len(value) != 2:
        st.info("Pick both a start and an end date in the sidebar.")
        st.stop()
    start, end = pd.Timestamp(value[0]), pd.Timestamp(value[1])
    return start, end
