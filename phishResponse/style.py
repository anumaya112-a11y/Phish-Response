from pathlib import Path

import streamlit as st


LOGO_IMAGE_PATH = "Logo.png"


def load_css():
    st.html(
        """
        <style>
        :root {
            --phish-background: #F0EAD2;
            --phish-surface: #DDE5B6;
            --phish-sidebar: #DDE5B6;
            --phish-text: #3F342D;
            --phish-heading: #34291F;
            --phish-primary: #46352B;
            --phish-primary-hover: #9CAF68;
            --phish-accent: #ADC178;
            --phish-border: #81664F;
            --phish-sidebar-border: #81664F;
            --phish-input-background: #FBFAF4;
            --phish-decoration-dot: rgb(108 88 76 / 8%);
            --phish-decoration-sage: rgb(173 193 120 / 12%);
            --phish-decoration-warm: rgb(169 132 103 / 8%);
            --phish-decoration-wave: rgb(108 88 76 / 3%);
            --phish-divider: rgb(112 134 74 / 55%);
            --phish-nav-indicator: #70864A;
            --phish-nav-hover: #E5EBCF;
            --phish-nav-active: #D3DFA8;
            --phish-nav-active-text: #34291F;
            --phish-button-hover-text: #34291F;
            --phish-nav-hover-border: rgb(156 175 104 / 45%);
            --phish-nav-divider: rgb(129 102 79 / 28%);
            --phish-nav-shadow: rgb(52 41 31 / 10%);
            --phish-card-reported: #78934F;
            --phish-card-assessment: #A98467;
            --phish-card-resolved: #587B62;
            --phish-card-reported-corner: rgb(120 147 79 / 24%);
            --phish-card-assessment-corner: rgb(169 132 103 / 22%);
            --phish-card-resolved-corner: rgb(88 123 98 / 22%);
        }

        body {
            font-size: 20px;
        }

        .stApp {
            background-color: var(--phish-background);
            color: var(--phish-text);
            background-image:
                radial-gradient(circle, var(--phish-decoration-dot) 1px, transparent 1.5px),
                radial-gradient(ellipse at 12% 18%, var(--phish-decoration-sage), transparent 28%),
                radial-gradient(ellipse at 88% 72%, var(--phish-decoration-warm), transparent 30%),
                repeating-radial-gradient(
                    ellipse at 0% 100%,
                    transparent 0 42px,
                    var(--phish-decoration-wave) 43px 44px,
                    transparent 45px 70px
                );
            background-size: 30px 30px, auto, auto, auto;
            background-attachment: fixed;
        }

        .stApp p,
        .stApp li,
        .stApp label,
        .stApp [data-testid="stCaptionContainer"] {
            color: var(--phish-text);
            font-size: 1.2rem;
        }

        .block-container {
            max-width: 1100px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        .st-key-dashboard-hero {
            min-height: 160px;
            padding: 1.75rem;
            border-radius: 16px;
            background-color: var(--phish-surface);
        }

        .phish-decorative-divider {
            display: flex;
            align-items: center;
            gap: 0.7rem;
            margin: 0.8rem 0 1.2rem;
            color: var(--phish-nav-indicator);
        }

        .phish-decorative-divider::before,
        .phish-decorative-divider::after {
            height: 1px;
            flex: 1;
            content: "";
            background: linear-gradient(
                90deg,
                transparent,
                var(--phish-divider),
                transparent
            );
        }

        .phish-decorative-divider svg {
            display: block;
            width: 18px;
            height: 20px;
            fill: currentColor;
        }

        .phish-footer-divider {
            margin-top: 2rem;
            margin-bottom: 0.6rem;
        }

        .phish-footer-note {
            color: var(--phish-text);
            font-size: 0.9rem;
            text-align: center;
        }

        h1, h2, h3 {
            color: var(--phish-heading);
        }

        h1 {
            font-size: 2.8rem;
            font-weight: 700;
        }

        h2 {
            font-size: 2.25rem;
        }

        h3 {
            font-size: 1.75rem;
        }

        [data-testid="stSidebar"] {
            background-color: var(--phish-sidebar);
            border-right: 1px solid var(--phish-sidebar-border);
        }

        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: var(--phish-heading);
        }

        .st-key-main_navigation [role="radiogroup"] {
            gap: 0.4rem;
        }

        .st-key-main_navigation [role="radiogroup"] label {
            width: 100%;
            min-height: 50px;
            padding: 0.7rem 0.9rem;
            font-size: 1.1rem;
            font-weight: 600;
            border: 1px solid transparent;
            border-left: 4px solid transparent;
            border-radius: 9px;
            background-color: transparent;
            color: var(--phish-text);
            transition:
                background-color 160ms ease,
                border-color 160ms ease,
                box-shadow 160ms ease,
                transform 160ms ease;
        }

        .st-key-main_navigation [role="radiogroup"] label:nth-of-type(2),
        .st-key-main_navigation [role="radiogroup"] label:nth-of-type(5) {
            margin-top: 0.45rem;
            padding-top: 0.9rem;
            border-top: 1px solid var(--phish-nav-divider);
        }

        .st-key-main_navigation [role="radiogroup"] label > div {
            gap: 0.7rem;
        }

        .st-key-main_navigation [role="radiogroup"] label span {
            color: var(--phish-nav-indicator);
            transition: color 160ms ease;
        }

        .st-key-main_navigation [role="radiogroup"] label:has(input:checked),
        .st-key-main_navigation [role="radiogroup"] label:has(
            [role="radio"][aria-checked="true"]
        ) {
            border-left-color: var(--phish-nav-indicator);
            background-color: var(--phish-nav-active);
            color: var(--phish-nav-active-text);
            font-weight: 700;
            box-shadow: 0 2px 8px var(--phish-nav-shadow);
        }

        .st-key-main_navigation [role="radiogroup"] label:hover {
            border-color: var(--phish-nav-hover-border);
            border-left-color: var(--phish-nav-indicator);
            background-color: var(--phish-nav-hover);
            color: var(--phish-heading);
            transform: translateX(3px);
            box-shadow: 0 3px 9px var(--phish-nav-shadow);
        }

        .st-key-main_navigation [role="radiogroup"] label:active {
            background-color: var(--phish-nav-active);
            transform: translateX(1px);
        }

        .st-key-main_navigation [role="radiogroup"] label:focus-within {
            outline: 2px solid var(--phish-nav-indicator);
            outline-offset: 2px;
        }

        @media (prefers-reduced-motion: reduce) {
            .st-key-main_navigation [role="radiogroup"] label,
            .st-key-main_navigation [role="radiogroup"] label span {
                transition: none;
            }
        }

        .stButton > button,
        .stDownloadButton > button,
        [data-testid="stFormSubmitButton"] button {
            background-color: var(--phish-accent);
            color: var(--phish-heading);
            border: 0;
            border-radius: 8px;
            padding: 0.55rem 1rem;
            font-size: 1.2rem;
            font-weight: 600;
        }

        .stButton > button:hover,
        .stDownloadButton > button:hover,
        [data-testid="stFormSubmitButton"] button:hover {
            background-color: var(--phish-nav-hover);
            color: var(--phish-button-hover-text) !important;
            border: 0;
            box-shadow: 0 0 0 2px var(--phish-accent);
        }

        .stButton > button:active,
        .stDownloadButton > button:active,
        [data-testid="stFormSubmitButton"] button:active {
            background-color: var(--phish-nav-active) !important;
            color: var(--phish-heading) !important;
            transform: translateY(1px);
        }

        [data-testid="stForm"] {
            background-color: var(--phish-surface);
            padding: 1.25rem;
            border: 1px solid var(--phish-border);
            border-radius: 12px;
        }

        input, textarea {
            border-radius: 6px !important;
            font-size: 1.1rem !important;
            background-color: var(--phish-input-background) !important;
            color: var(--phish-text) !important;
        }

        [data-testid="stMetricLabel"],
        [data-testid="stMetricValue"] {
            font-size: 1.2rem;
        }

        [class*="st-key-dashboard-card-"] {
            position: relative;
            min-height: 205px;
            overflow: hidden;
            padding: 1.35rem 1.4rem;
            border: 1px solid var(--phish-border);
            border-top: 4px solid var(--dashboard-card-accent, #70864A);
            border-radius: 14px;
            background-color: var(--phish-surface);
            background-image: linear-gradient(
                135deg,
                transparent 0 90%,
                var(--dashboard-card-corner, rgb(173 193 120 / 28%)) 90% 100%
            );
        }

        .st-key-dashboard-card-reported {
            --dashboard-card-accent: var(--phish-card-reported);
            --dashboard-card-corner: var(--phish-card-reported-corner);
        }

        .st-key-dashboard-card-assessment {
            --dashboard-card-accent: var(--phish-card-assessment);
            --dashboard-card-corner: var(--phish-card-assessment-corner);
        }

        .st-key-dashboard-card-resolved {
            --dashboard-card-accent: var(--phish-card-resolved);
            --dashboard-card-corner: var(--phish-card-resolved-corner);
        }

        [class*="st-key-dashboard-card-"] [data-testid="stMarkdownContainer"] {
            position: relative;
            z-index: 1;
            min-height: 2rem;
            color: var(--dashboard-card-accent, #70864A);
            line-height: 1;
        }

        [class*="st-key-dashboard-card-"] [data-testid="stMarkdownContainer"] p {
            margin: 0 0 0.35rem;
            color: inherit;
            font-size: 1.7rem !important;
            line-height: 1.2;
        }

        [class*="st-key-dashboard-card-"] [data-testid="stMetric"] {
            position: relative;
            z-index: 1;
            padding: 0.6rem 0 0;
            border: 0;
            background: transparent;
        }

        [class*="st-key-dashboard-card-"] [data-testid="stMetricLabel"],
        [class*="st-key-dashboard-card-"] [data-testid="stMetricLabel"] div,
        [class*="st-key-dashboard-card-"] [data-testid="stMetricLabel"] p {
            color: var(--phish-text);
            font-size: 1.15rem !important;
            font-weight: 600;
            line-height: 1.35;
        }

        [class*="st-key-dashboard-card-"] [data-testid="stMetricValue"],
        [class*="st-key-dashboard-card-"] [data-testid="stMetricValue"] div {
            color: var(--phish-heading);
            font-size: 3.2rem !important;
            font-weight: 750;
            line-height: 1.15;
        }

        .st-key-workflow-step-1,
        .st-key-workflow-step-2,
        .st-key-workflow-step-3,
        .st-key-workflow-step-4,
        .st-key-workflow-step-5 {
            background-image: linear-gradient(
                135deg,
                transparent 0 88%,
                var(--phish-workflow-corner, rgb(173 193 120 / 22%)) 88% 100%
            );
        }

        [data-testid="stForm"] hr {
            border: 0;
            height: 1px;
            background: linear-gradient(
                90deg,
                transparent,
                var(--phish-divider),
                transparent
            );
        }

        [data-testid="stAlert"] {
            border-radius: 10px;
        }

        hr {
            border-color: var(--phish-border);
        }

        @keyframes phish-fade-up {
            from {
                opacity: 0;
                transform: translateY(12px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        @keyframes phish-feedback-in {
            from {
                opacity: 0;
                transform: scale(0.98);
            }
            to {
                opacity: 1;
                transform: scale(1);
            }
        }

        .st-key-workflow-step-1,
        .st-key-workflow-step-2,
        .st-key-workflow-step-3,
        .st-key-workflow-step-4,
        .st-key-workflow-step-5 {
            animation: phish-fade-up 480ms cubic-bezier(0.2, 0.7, 0.2, 1) both;
            transition: transform 180ms ease, box-shadow 180ms ease;
        }

        .st-key-workflow-step-1 { animation-delay: 0ms; }
        .st-key-workflow-step-2 { animation-delay: 70ms; }
        .st-key-workflow-step-3 { animation-delay: 140ms; }
        .st-key-workflow-step-4 { animation-delay: 210ms; }
        .st-key-workflow-step-5 { animation-delay: 280ms; }

        @media (hover: hover) {
            .st-key-workflow-step-1:hover,
            .st-key-workflow-step-2:hover,
            .st-key-workflow-step-3:hover,
            .st-key-workflow-step-4:hover,
            .st-key-workflow-step-5:hover {
                transform: translateY(-3px);
                box-shadow: 0 0 0 1px var(--phish-accent),
                    0 8px 20px rgb(108 88 76 / 14%);
            }
        }

        .st-key-report-success-feedback,
        .st-key-assessment-success-feedback,
        .st-key-checklist-success-feedback,
        .st-key-responsibility-success-feedback,
        .st-key-resolved-success-feedback {
            animation: phish-feedback-in 320ms ease-out both;
        }

        @media (prefers-reduced-motion: reduce) {
            .st-key-workflow-step-1,
            .st-key-workflow-step-2,
            .st-key-workflow-step-3,
            .st-key-workflow-step-4,
            .st-key-workflow-step-5,
            .st-key-report-success-feedback,
            .st-key-assessment-success-feedback,
            .st-key-checklist-success-feedback,
            .st-key-responsibility-success-feedback,
            .st-key-resolved-success-feedback {
                animation: none;
                transition: none;
            }
        }
        </style>
        """
    )


def set_theme(dark_mode):
    if not dark_mode:
        return

    dark_variables = {
        "--phish-background": "#171D19",
        "--phish-surface": "#252F28",
        "--phish-sidebar": "#202A23",
        "--phish-text": "#E1E8DD",
        "--phish-heading": "#F2F5EC",
        "--phish-primary": "#A8C978",
        "--phish-primary-hover": "#BDD894",
        "--phish-accent": "#718D55",
        "--phish-border": "#586750",
        "--phish-sidebar-border": "#455245",
        "--phish-input-background": "#1C251F",
        "--phish-decoration-dot": "rgb(218 232 205 / 7%)",
        "--phish-decoration-sage": "rgb(135 171 99 / 10%)",
        "--phish-decoration-warm": "rgb(169 181 147 / 6%)",
        "--phish-decoration-wave": "rgb(218 232 205 / 3%)",
        "--phish-divider": "rgb(173 201 137 / 45%)",
        "--phish-nav-indicator": "#B5D58B",
        "--phish-nav-hover": "#344334",
        "--phish-nav-active": "#344334",
        "--phish-nav-active-text": "#F2F5EC",
        "--phish-button-hover-text": "#F2F5EC",
        "--phish-nav-hover-border": "rgb(181 213 139 / 45%)",
        "--phish-nav-divider": "rgb(193 207 182 / 20%)",
        "--phish-nav-shadow": "rgb(0 0 0 / 22%)",
        "--phish-card-reported": "#A9CF78",
        "--phish-card-assessment": "#D2AB82",
        "--phish-card-resolved": "#86B99A",
        "--phish-card-reported-corner": "rgb(169 207 120 / 18%)",
        "--phish-card-assessment-corner": "rgb(210 171 130 / 16%)",
        "--phish-card-resolved-corner": "rgb(134 185 154 / 16%)",
        "--phish-workflow-corner": "rgb(173 201 137 / 10%)",
    }
    variable_rules = "\n".join(
        f"{name}: {value};" for name, value in dark_variables.items()
    )
    st.html(
        f"""
        <style>
        .stApp {{
            {variable_rules}
            color-scheme: dark;
        }}

        .stApp [data-testid="stMarkdownContainer"],
        .stApp [data-testid="stMarkdownContainer"] p,
        .stApp [data-testid="stMarkdownContainer"] li,
        .stApp [data-testid="stMarkdownContainer"] strong,
        .stApp [data-testid="stMarkdownContainer"] em,
        .stApp [data-testid="stWidgetLabel"],
        .stApp [data-testid="stWidgetLabel"] p,
        .stApp [data-testid="stCaptionContainer"],
        .stApp [data-testid="stCaptionContainer"] p,
        .stApp [data-testid="stMetricLabel"],
        .stApp [data-testid="stMetricValue"],
        .stApp [data-testid="stTable"] th,
        .stApp [data-testid="stTable"] td,
        .stApp [data-testid="stDataFrame"] th,
        .stApp [data-testid="stDataFrame"] td,
        .stApp [data-testid="stAlert"] p,
        .stApp [data-testid="stAlert"] span,
        .stApp [data-testid="stRadio"] label,
        .stApp [data-testid="stCheckbox"] label,
        .stApp [role="option"] {{
            color: var(--phish-text);
        }}

        .stApp h1,
        .stApp h2,
        .stApp h3,
        .stApp h4,
        .stApp [data-testid="stHeading"] {{
            color: var(--phish-heading);
        }}

        .stApp [data-baseweb="input"] input,
        .stApp [data-baseweb="textarea"] textarea,
        .stApp [data-baseweb="select"] input {{
            color: var(--phish-text);
            -webkit-text-fill-color: var(--phish-text);
            caret-color: var(--phish-text);
        }}

        .stApp [data-baseweb="select"] > div {{
            background-color: var(--phish-input-background);
            color: var(--phish-text);
        }}

        .stApp input::placeholder,
        .stApp textarea::placeholder {{
            color: var(--phish-text);
            opacity: 0.65;
        }}
        </style>
        """
    )


def show_dashboard_hero_logo():
    image_path = Path(LOGO_IMAGE_PATH)
    if not image_path.is_absolute():
        image_path = Path(__file__).parent / image_path

    if not image_path.is_file():
        st.error(f"Dashboard logo image not found: {image_path}")
        return

    _, center, _ = st.columns([1, 2, 1])
    with center:
        st.image(
            str(image_path),
            width=440,
            caption="PhishResponse incident response support system",
        )


def show_logo():
    if not LOGO_IMAGE_PATH:
        return

    image_path = Path(LOGO_IMAGE_PATH)
    if not image_path.is_absolute():
        image_path = Path(__file__).parent / image_path

    if not image_path.is_file():
        st.error(f"Logo image not found: {image_path}")
        return

    st.logo(str(image_path), size="small")


def show_decorative_divider(footer=False):
    divider_class = (
        "phish-decorative-divider phish-footer-divider"
        if footer
        else "phish-decorative-divider"
    )
    st.html(
        f"""
        <div class="{divider_class}" aria-hidden="true">
            <svg viewBox="0 0 24 28" focusable="false">
                <path d="M12 1 22 5v7c0 6.7-4.1 11.6-10 15C6.1 23.6 2 18.7 2 12V5l10-4Zm0 3.2L5 7v5c0 5 2.8 8.9 7 11.7 4.2-2.8 7-6.7 7-11.7V7l-7-2.8Z"/>
            </svg>
        </div>
        """
    )


def priority_icon(priority):
    icons = {
        "High": "priority_high",
        "Medium": "warning",
        "Low": "check_circle",
        "Not assessed": "help",
        "Not set": "help",
    }
    return f":material/{icons.get(priority, 'info')}:"


def status_icon(status):
    icons = {
        "Reported": "mark_email_unread",
        "Under Assessment": "manage_search",
        "Resolved": "check_circle",
    }
    return f":material/{icons.get(status, 'info')}:"