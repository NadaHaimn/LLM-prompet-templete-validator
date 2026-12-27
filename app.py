"""Streamlit web interface for LLM Prompt Template Validator."""

import pandas as pd
import streamlit as st

from src.validator import PRESETS, THEME, render_template, validate_template

st.set_page_config(
    page_title="LLM Prompt Template Validator",
    page_icon="🧩",
    layout="wide",
)

# Apply the shared THEME palette so Web & Desktop look identical
st.markdown(
    f"""
    <style>
      .stApp {{
        background-color: {THEME['bg']};
        color: {THEME['text']};
      }}
      .app-header {{
        background: {THEME['surface']};
        border: 1px solid {THEME['border']};
        border-radius: 14px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1.25rem;
      }}
      .app-title {{
        margin: 0;
        font-size: 1.7rem;
        font-weight: 800;
        color: {THEME['text']};
      }}
      .app-sub {{
        margin: 0.25rem 0 0;
        color: {THEME['muted']};
        font-size: 0.95rem;
      }}
      .status-ok {{
        background: {THEME['success_bg']};
        border: 1px solid {THEME['success']};
        color: {THEME['success']};
        padding: 0.85rem 1rem;
        border-radius: 10px;
        font-weight: 700;
        margin-bottom: 1rem;
      }}
      .status-err {{
        background: {THEME['error_bg']};
        border: 1px solid {THEME['error']};
        color: {THEME['error']};
        padding: 0.85rem 1rem;
        border-radius: 10px;
        font-weight: 700;
        margin-bottom: 1rem;
      }}
      .metric-box {{
        background: {THEME['surface']};
        border: 1px solid {THEME['border']};
        border-radius: 10px;
        padding: 0.85rem 1rem;
        text-align: center;
      }}
      .metric-val {{
        font-size: 1.5rem;
        font-weight: 800;
        color: {THEME['accent']};
      }}
      .metric-lbl {{
        font-size: 0.8rem;
        color: {THEME['muted']};
      }}
      .pill-row {{
        display: flex;
        flex-wrap: wrap;
        gap: 0.45rem;
        margin: 0.5rem 0 1rem;
      }}
      .pill {{
        background: {THEME['input_bg']};
        border: 1px solid {THEME['accent_2']};
        color: {THEME['accent']};
        padding: 0.25rem 0.7rem;
        border-radius: 999px;
        font-family: monospace;
        font-size: 0.85rem;
        font-weight: 600;
      }}
      .preview-box {{
        background: {THEME['input_bg']};
        border: 1px solid {THEME['border']};
        border-radius: 10px;
        padding: 1rem;
        font-family: monospace;
        white-space: pre-wrap;
        color: {THEME['text']};
      }}
      .stTextArea textarea {{
        background-color: {THEME['input_bg']} !important;
        color: {THEME['text']} !important;
        border: 1px solid {THEME['border']} !important;
        font-family: monospace !important;
      }}
    </style>
    """,
    unsafe_allow_html=True,
)

# Header
st.markdown(
    """
    <div class="app-header">
      <div class="app-title">🧩 LLM Prompt Template Validator</div>
      <p class="app-sub">
        Parse, validate, and test placeholder syntax (<code>{variable}</code>) for generative LLM prompts.
      </p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "template_text" not in st.session_state:
    st.session_state["template_text"] = PRESETS["Valid Prompt"]

# Preset Bar
preset_cols = st.columns(len(PRESETS) + 1)
for idx, (label, sample) in enumerate(PRESETS.items()):
    if preset_cols[idx].button(label, use_container_width=True):
        st.session_state["template_text"] = sample
if preset_cols[-1].button("Clear", use_container_width=True):
    st.session_state["template_text"] = ""

st.write("")

# Two-column workspace (mirrors Tkinter desktop layout)
left_col, right_col = st.columns([1.05, 1], gap="large")

with left_col:
    st.subheader("Prompt Template")
    template_text = st.text_area(
        "Enter your prompt template",
        key="template_text",
        height=190,
        label_visibility="collapsed",
        placeholder="Write a {tone} summary about {topic}...",
    )
    validate_clicked = st.button("Validate Template", type="primary", use_container_width=True)

result = validate_template(template_text)

with right_col:
    st.subheader("Validation Diagnostics")
    if result.is_valid:
        st.markdown(
            '<div class="status-ok">✔ VALID TEMPLATE — All placeholders & braces are balanced.</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="status-err">✖ {result.error_message}</div>',
            unsafe_allow_html=True,
        )

    # 3 Metric cards
    m1, m2, m3 = st.columns(3)
    m1.markdown(
        f'<div class="metric-box"><div class="metric-val">{len(result.tokens)}</div><div class="metric-lbl">Total Tokens</div></div>',
        unsafe_allow_html=True,
    )
    m2.markdown(
        f'<div class="metric-box"><div class="metric-val">{len(result.placeholders)}</div><div class="metric-lbl">Placeholders</div></div>',
        unsafe_allow_html=True,
    )
    m3.markdown(
        f'<div class="metric-box"><div class="metric-val">{len(result.unique_placeholders)}</div><div class="metric-lbl">Unique Variables</div></div>',
        unsafe_allow_html=True,
    )

    # Placeholder pills
    st.markdown("**Detected Placeholders**")
    if result.unique_placeholders:
        pills_html = "".join(
            f'<span class="pill">{{{p}}}</span>' for p in result.unique_placeholders
        )
        st.markdown(f'<div class="pill-row">{pills_html}</div>', unsafe_allow_html=True)
    else:
        st.caption("No placeholders detected.")

    # Token stream table
    st.markdown("**Lexer Token Stream**")
    if result.tokens:
        token_df = pd.DataFrame(
            [
                {"#": i + 1, "Token Type": tok.type, "Value": tok.value or ""}
                for i, tok in enumerate(result.tokens)
            ]
        )
        st.dataframe(token_df, use_container_width=True, hide_index=True, height=220)
    else:
        st.caption("Fix the error above to inspect the token stream.")

# Live Variable Tester in Left Column (when valid & placeholders exist)
with left_col:
    if result.is_valid and result.unique_placeholders:
        st.divider()
        st.subheader("Live Preview Tester")
        values = {}
        var_cols = st.columns(2)
        for i, var in enumerate(result.unique_placeholders):
            with var_cols[i % 2]:
                values[var] = st.text_input(
                    f"{{{var}}}",
                    key=f"var_{var}",
                    placeholder=f"Value for {var}",
                )
        rendered = render_template(template_text, values)
        st.markdown("**Rendered Prompt**")
        st.markdown(f'<div class="preview-box">{rendered}</div>', unsafe_allow_html=True)
