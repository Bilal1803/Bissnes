"""UI components and iOS-like styling for Streamlit."""

from __future__ import annotations

import os

import streamlit as st


def apply_ios_style() -> None:
    st.set_page_config(page_title="Producer Platform", page_icon="🚀", layout="wide")
    st.markdown(
        """
        <style>
        :root {
            --bg: #f4f6fb;
            --card: #ffffff;
            --text: #0f172a;
            --muted: #5b6475;
            --accent: #2563eb;
            --success: #16a34a;
            --shadow: 0 8px 30px rgba(15, 23, 42, 0.08);
            --radius: 20px;
        }
        html, body, [data-testid="stAppViewContainer"] {
            background: var(--bg);
            color: var(--text);
            font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", sans-serif;
        }
        .block-container {
            max-width: 1220px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }
        .ios-card {
            background: var(--card);
            border-radius: var(--radius);
            padding: 1.2rem 1.4rem;
            box-shadow: var(--shadow);
            margin-bottom: 1rem;
        }
        .ios-title {
            font-size: 1.5rem;
            font-weight: 650;
            margin-bottom: .3rem;
        }
        .ios-subtitle {
            color: var(--muted);
            margin-bottom: .8rem;
        }
        .stButton>button {
            border-radius: 14px;
            border: none;
            background: var(--accent);
            color: #fff;
            padding: 0.55rem 1rem;
            font-weight: 600;
        }
        .pill {
            display: inline-block;
            background: #eef2ff;
            color: #1e3a8a;
            padding: .25rem .65rem;
            border-radius: 999px;
            font-size: .8rem;
            margin-right: .4rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def card(title: str, subtitle: str = "") -> None:
    subtitle_html = f"<div class='ios-subtitle'>{subtitle}</div>" if subtitle else ""
    st.markdown(
        f"<div class='ios-card'><div class='ios-title'>{title}</div>{subtitle_html}</div>",
        unsafe_allow_html=True,
    )


def telegram_button() -> None:
    url = os.getenv("TELEGRAM_CHANNEL_URL", "https://t.me/")
    st.link_button("Перейти в Telegram-канал", url=url, use_container_width=True)
