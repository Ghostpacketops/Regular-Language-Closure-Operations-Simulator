
import streamlit as st


def load_styles():
    st.markdown(
        """
        <style>

        /* =========================================
           GLOBAL COLOUR PALETTE
        ========================================= */

        :root {
            --main-bg: #FDFBF8;
            --secondary-bg: #F7F3EE;
            --card-bg: #FFFFFF;
            --soft-beige: #F0E8DE;

            --primary-accent: #A88D75;
            --secondary-accent: #C3AD98;

            --main-text: #55483D;
            --secondary-text: #928477;

            --border-color: #EEE6DC;
            --hover-bg: #F2EBE3;
            --button-hover: #92765F;
        }

        /* =========================================
           APPLICATION BACKGROUND
        ========================================= */

        .stApp {
            background-color: var(--main-bg);
            color: var(--main-text);
        }

        [data-testid="stAppViewContainer"] {
            background-color: var(--main-bg);
        }

        [data-testid="stMain"] {
            background-color: var(--main-bg);
        }

        /* Main content spacing */

        .block-container {
            max-width: 1450px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        /* =========================================
           TYPOGRAPHY
        ========================================= */

        html, body, [class*="css"] {
            font-family: "Inter", "Manrope", sans-serif;
        }

        h1, h2, h3, h4, h5, h6 {
            color: var(--main-text) !important;
            letter-spacing: -0.4px;
        }

        p, label, li {
            color: var(--main-text);
        }

        .muted-text {
            color: var(--secondary-text);
            font-size: 14px;
        }

        /* =========================================
           SIDEBAR
        ========================================= */

        section[data-testid="stSidebar"] {
            background-color: var(--secondary-bg);
            border-right: 1px solid var(--border-color);
        }

        section[data-testid="stSidebar"] > div {
            background-color: var(--secondary-bg);
        }

        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] label {
            color: var(--main-text);
        }

        section[data-testid="stSidebar"] [data-testid="stRadio"] label {
            padding: 9px 10px;
            border-radius: 10px;
        }

        section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
            background-color: var(--hover-bg);
        }

        /* =========================================
           DASHBOARD HERO
        ========================================= */

        .hero {
            background-color: var(--secondary-bg);
            border: 1px solid var(--border-color);
            border-left: 4px solid var(--primary-accent);
            border-radius: 12px;
            padding: 25px 28px;
            margin: 12px 0 25px 0;
        }

        .hero-title {
            color: var(--main-text);
            font-size: 30px;
            font-weight: 700;
            margin-bottom: 8px;
        }

        .hero-description {
            color: var(--secondary-text);
            font-size: 15px;
            line-height: 1.7;
        }

        /* =========================================
           METRIC CARDS
        ========================================= */

        [data-testid="stMetric"] {
            background-color: var(--card-bg);
            border: 1px solid var(--border-color);
            padding: 17px;
            border-radius: 12px;
        }

        [data-testid="stMetricLabel"] {
            color: var(--secondary-text);
        }

        [data-testid="stMetricValue"] {
            color: var(--primary-accent);
        }

        /* =========================================
           CARDS AND CONTAINERS
        ========================================= */

        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 12px;
        }

        [data-testid="stExpander"] {
            background-color: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 12px;
        }

        /* =========================================
           BUTTONS
        ========================================= */

        .stButton button,
        .stFormSubmitButton button {
            background-color: var(--primary-accent);
            color: #FFFFFF;
            border: 1px solid var(--primary-accent);
            border-radius: 10px;
            font-weight: 600;
            transition: all 0.2s ease;
        }

        .stButton button:hover,
        .stFormSubmitButton button:hover {
            background-color: var(--button-hover);
            border-color: var(--button-hover);
            color: #FFFFFF;
        }

        .stButton button:focus,
        .stFormSubmitButton button:focus {
            border-color: var(--button-hover);
            box-shadow: 0 0 0 2px rgba(168, 141, 117, 0.2);
        }

        /* =========================================
           INPUTS AND FORMS
        ========================================= */

        input, textarea {
            background-color: var(--card-bg) !important;
            color: var(--main-text) !important;
            border-color: var(--border-color) !important;
            border-radius: 10px !important;
        }

        [data-baseweb="select"] > div {
            background-color: var(--card-bg);
            border-color: var(--border-color);
            border-radius: 10px;
        }

        [data-baseweb="popover"] {
            background-color: var(--card-bg);
            border: 1px solid var(--border-color);
        }

        [data-baseweb="menu"] {
            background-color: var(--card-bg);
        }

        [data-baseweb="menu"] li:hover {
            background-color: var(--hover-bg);
        }

        /* =========================================
           TABLES
        ========================================= */

        [data-testid="stDataFrame"] {
            border: 1px solid var(--border-color);
            border-radius: 10px;
            overflow: hidden;
        }

        [data-testid="stTable"] {
            background-color: var(--card-bg);
        }

        /* =========================================
           ALERTS AND NOTIFICATIONS
        ========================================= */

        [data-testid="stAlert"] {
            border-radius: 10px;
        }

        /* =========================================
           DIVIDERS
        ========================================= */

        hr {
            border-color: var(--border-color);
        }

        /* =========================================
           OPERATION FORMULAS
        ========================================= */

        .operation-formula {
            color: var(--primary-accent);
            font-size: 28px;
            font-weight: 700;
            padding: 8px 0;
            line-height: 1.4;
        }

        /* =========================================
           FOOTER
        ========================================= */

        .app-footer {
            color: var(--secondary-text);
            font-size: 12px;
            text-align: center;
            padding-top: 25px;
        }

        /* =========================================
           LINKS AND HOVER STATES
        ========================================= */

        a {
            color: var(--button-hover);
        }

        a:hover {
            color: var(--primary-accent);
        }

        /* =========================================
           SCROLLBAR
        ========================================= */

        ::-webkit-scrollbar {
            width: 8px;
        }

        ::-webkit-scrollbar-track {
            background: var(--secondary-bg);
        }

        ::-webkit-scrollbar-thumb {
            background: var(--secondary-accent);
            border-radius: 10px;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: var(--primary-accent);
        }

        </style>
        """,
        unsafe_allow_html=True
    )
