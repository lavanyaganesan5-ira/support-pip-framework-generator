import streamlit as st

from utils.anthropic_client import AnthropicClientError, generate_pip


FOCUS_AREAS = {
    "Case Ownership & Customer Communication": (
        "Owns outcomes end-to-end, sets clear expectations, follows up proactively"
    ),
    "Operational Ownership & Queue Discipline": (
        "Manages active queue, prepares clean handoffs, accountable for coverage"
    ),
    "Troubleshooting & Problem Resolution": (
        "Uses structured method (isolate, reproduce, validate, confirm), documents root cause"
    ),
    "Technical Skill Building": (
        "Participates in training, shadows seniors, keeps a learning log"
    ),
    "Collaboration & Escalation Readiness": (
        "Engages in team channels, swarms on hard issues, escalates with full context"
    ),
    "Documentation & Knowledge Contribution": (
        "Updates docs, writes reusable root-cause notes, creates KB articles"
    ),
    "Continuous Improvement & Customer Advocacy": (
        "Reports product issues with repro steps, identifies automation opportunities"
    ),
}

ROLE_LEVELS = ["Associate", "Mid-level", "Senior", "Lead"]


st.set_page_config(
    page_title="Performance Improvement Plan Generator",
    page_icon=":clipboard:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        :root {
            color-scheme: dark;
        }

        .stApp {
            background:
                radial-gradient(circle at top left, rgba(64, 92, 255, 0.20), transparent 34rem),
                linear-gradient(135deg, #090d18 0%, #111827 48%, #0b1120 100%);
            color: #e5e7eb;
        }

        .block-container {
            padding-top: 3rem;
            padding-bottom: 4rem;
            max-width: 1180px;
        }

        h1, h2, h3 {
            color: #f8fafc;
        }

        .hero {
            border: 1px solid rgba(148, 163, 184, 0.24);
            border-radius: 24px;
            padding: 2rem;
            background: rgba(15, 23, 42, 0.72);
            box-shadow: 0 24px 80px rgba(2, 6, 23, 0.36);
            margin-bottom: 1.5rem;
        }

        .hero p {
            color: #cbd5e1;
            font-size: 1.05rem;
            margin-bottom: 0;
        }

        .input-card, .pip-card, .library-card, .principle-card {
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 20px;
            background: rgba(15, 23, 42, 0.78);
            box-shadow: 0 18px 60px rgba(2, 6, 23, 0.28);
            padding: 1.4rem;
        }

        .principle-card {
            min-height: 100%;
        }

        .principle-card strong {
            color: #bfdbfe;
        }

        .stTextArea textarea, .stSelectbox div[data-baseweb="select"], .stNumberInput input {
            background-color: rgba(30, 41, 59, 0.92);
            color: #f8fafc;
            border-color: rgba(148, 163, 184, 0.32);
        }

        div.stButton > button {
            border-radius: 12px;
            border: 1px solid rgba(96, 165, 250, 0.6);
            background: linear-gradient(135deg, #2563eb, #7c3aed);
            color: white;
            font-weight: 700;
            padding: 0.65rem 1.2rem;
            width: 100%;
        }

        div.stButton > button:hover {
            border-color: #bfdbfe;
            box-shadow: 0 0 0 3px rgba(96, 165, 250, 0.18);
        }

        .focus-pill {
            display: inline-block;
            padding: 0.35rem 0.7rem;
            margin: 0.2rem 0.25rem 0.2rem 0;
            border-radius: 999px;
            background: rgba(37, 99, 235, 0.16);
            color: #bfdbfe;
            border: 1px solid rgba(96, 165, 250, 0.28);
            font-size: 0.84rem;
        }

        .pip-card {
            margin-top: 1.25rem;
        }

        .library-card {
            margin-top: 1rem;
        }

        .muted {
            color: #94a3b8;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def initialize_state() -> None:
    if "generated_pip" not in st.session_state:
        st.session_state.generated_pip = None
    if "saved_pips" not in st.session_state:
        st.session_state.saved_pips = []


def render_focus_areas() -> None:
    st.subheader("Embedded support engineering focus areas")
    focus_html = "".join(
        f'<span class="focus-pill">{area}</span>' for area in FOCUS_AREAS
    )
    st.markdown(focus_html, unsafe_allow_html=True)


def render_design_principles() -> None:
    st.subheader("PIP design principles")
    principles = [
        "Every goal must be specific and have a number, not vague language.",
        "Require sustained performance over consecutive weeks, not a single good week.",
        "Communication itself is a tracked behavior, not just technical output.",
        "Support plan adjusts workload when needed, but never lowers the standard.",
        "Include weekly tracking from week one, not just an end-of-cycle review.",
    ]

    cols = st.columns([1, 1, 1, 1, 1])
    for col, principle in zip(cols, principles):
        with col:
            st.markdown(
                f'<div class="principle-card"><strong>{principle}</strong></div>',
                unsafe_allow_html=True,
            )


def build_generation_payload(
    situation: str,
    primary_concern_area: str,
    role_level: str,
    duration_weeks: int,
) -> dict[str, object]:
    return {
        "situation": situation.strip(),
        "primary_concern_area": primary_concern_area,
        "primary_concern_definition": FOCUS_AREAS[primary_concern_area],
        "role_level": role_level,
        "duration_weeks": duration_weeks,
        "focus_areas": FOCUS_AREAS,
    }


def render_library() -> None:
    st.header("Saved PIP Library")
    saved_pips = st.session_state.saved_pips

    if not saved_pips:
        st.info("No PIPs saved yet. Generate a PIP and save it to build your session library.")
        return

    for index, saved in enumerate(reversed(saved_pips), start=1):
        with st.expander(
            f"{index}. {saved['role_level']} - {saved['primary_concern_area']} "
            f"({saved['duration_weeks']} weeks)",
            expanded=index == 1,
        ):
            st.caption(saved["situation"])
            st.markdown(saved["content"])


initialize_state()

st.markdown(
    """
    <div class="hero">
        <h1>Performance Improvement Plan Generator</h1>
        <p>
            Internal tool for support engineering managers to create structured,
            fair, measurable, and consistent performance improvement plans.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

render_focus_areas()
render_design_principles()

left_col, right_col = st.columns([0.92, 1.08], gap="large")

with left_col:
    st.markdown('<div class="input-card">', unsafe_allow_html=True)
    st.subheader("PIP Inputs")

    with st.form("pip_generation_form"):
        situation = st.text_area(
            "Describe the performance situation",
            placeholder=(
                "Include role, specific gaps, duration, coaching already attempted, "
                "and any examples that should shape the plan."
            ),
            height=220,
        )
        primary_concern_area = st.selectbox(
            "Primary Concern Area",
            options=list(FOCUS_AREAS.keys()),
        )
        st.caption(FOCUS_AREAS[primary_concern_area])

        role_level = st.selectbox("Role Level", options=ROLE_LEVELS, index=1)
        duration_weeks = st.number_input(
            "PIP Duration (weeks)",
            min_value=1,
            max_value=26,
            value=8,
            step=1,
        )

        submitted = st.form_submit_button("Generate PIP")

    st.markdown("</div>", unsafe_allow_html=True)

with right_col:
    st.subheader("Generated PIP")

    if submitted:
        if not situation.strip():
            st.warning("Please describe the performance situation before generating a PIP.")
        else:
            payload = build_generation_payload(
                situation=situation,
                primary_concern_area=primary_concern_area,
                role_level=role_level,
                duration_weeks=int(duration_weeks),
            )

            with st.spinner("Generating a structured PIP with Claude..."):
                try:
                    content = generate_pip(payload)
                    st.session_state.generated_pip = {
                        "content": content,
                        "situation": situation.strip(),
                        "primary_concern_area": primary_concern_area,
                        "role_level": role_level,
                        "duration_weeks": int(duration_weeks),
                    }
                except AnthropicClientError as exc:
                    st.error(str(exc))

    if st.session_state.generated_pip:
        generated_pip = st.session_state.generated_pip
        st.markdown('<div class="pip-card">', unsafe_allow_html=True)
        st.markdown(generated_pip["content"])
        st.markdown("</div>", unsafe_allow_html=True)

        if st.button("Save to PIP Library", type="primary"):
            st.session_state.saved_pips.append(generated_pip.copy())
            st.success("Saved to the PIP Library for this session.")
    else:
        st.markdown(
            """
            <div class="pip-card">
                <p class="muted">
                    Complete the inputs and generate a PIP to see the structured plan here.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.divider()
render_library()
