import requests
import streamlit as st

API_BASE = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Hallucination Detector",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ─────────────────────────────────────────────────────────────────
st.markdown(
    """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,100..900;1,14..32,100..900&display=swap" rel="stylesheet">

<style>
/* ── Variables ──────────────────────────────────────── */
:root {
  --primary:   #10B981;
  --accent:    #34D399;
  --secondary: #F3F4F6;
  --bg:        #FFFFFF;
  --text:      #111827;
  --muted:     #6B7280;
  --border:    #E5E7EB;
}

/* ── Font everywhere ─────────────────────────────────── */
*, *::before, *::after {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
  box-sizing: border-box;
}

/* ── Hide Streamlit chrome ───────────────────────────── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem !important; }

/* ── App background ──────────────────────────────────── */
.stApp { background: var(--bg) !important; }
.stApp > div { background: var(--bg) !important; }

/* ── Sidebar ─────────────────────────────────────────── */
[data-testid="stSidebar"] {
  background: var(--secondary) !important;
  border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] .block-container {
  padding-top: 2rem !important;
}

/* ── Text areas ──────────────────────────────────────── */
.stTextArea textarea {
  border: 1.5px solid var(--border) !important;
  border-radius: 12px !important;
  padding: 16px !important;
  font-size: 14px !important;
  line-height: 1.6 !important;
  color: var(--text) !important;
  background: var(--bg) !important;
  transition: border-color 0.2s, box-shadow 0.2s !important;
  resize: vertical !important;
}
.stTextArea textarea:focus {
  border-color: var(--primary) !important;
  box-shadow: 0 0 0 3px rgba(16,185,129,0.12) !important;
  outline: none !important;
}
.stTextArea textarea::placeholder { color: #9CA3AF !important; }

/* ── Button ──────────────────────────────────────────── */
.stButton > button {
  background: linear-gradient(135deg, #10B981 0%, #34D399 100%) !important;
  color: #fff !important;
  border: none !important;
  border-radius: 12px !important;
  padding: 14px 28px !important;
  font-size: 15px !important;
  font-weight: 600 !important;
  letter-spacing: 0.2px !important;
  width: 100% !important;
  transition: opacity 0.2s, transform 0.15s, box-shadow 0.2s !important;
  cursor: pointer !important;
  box-shadow: 0 2px 12px rgba(16,185,129,0.3) !important;
}
.stButton > button:hover {
  opacity: 0.93 !important;
  transform: translateY(-1px) !important;
  box-shadow: 0 6px 20px rgba(16,185,129,0.4) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── Spinner ─────────────────────────────────────────── */
.stSpinner > div { border-top-color: var(--primary) !important; }

/* ── Divider ─────────────────────────────────────────── */
hr { border-color: var(--border) !important; }
</style>
""",
    unsafe_allow_html=True,
)

# ── Lucide SVG icon helpers ────────────────────────────────────────────────────
_ICONS = {
    "brain": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24"'
        ' fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 5a3 3 0 1 0-5.997.125 4 4 0 0 0-2.526 5.77 4 4 0 0 0 .556 6.588A4 4 0 1 0 12 18Z"/>'
        '<path d="M12 5a3 3 0 1 1 5.997.125 4 4 0 0 1 2.526 5.77 4 4 0 0 1-.556 6.588A4 4 0 1 1 12 18Z"/>'
        '<path d="M15 13a4.5 4.5 0 0 1-3-4 4.5 4.5 0 0 1-3 4"/>'
        '<path d="M17.599 6.5a3 3 0 0 0 .399-1.375"/>'
        '<path d="M6.003 5.125A3 3 0 0 0 6.401 6.5"/>'
        '<path d="M3.477 10.896a4 4 0 0 1 .585-.396"/>'
        '<path d="M19.938 10.5a4 4 0 0 1 .585.396"/>'
        '<path d="M6 18a4 4 0 0 1-1.967-.516"/>'
        '<path d="M19.967 17.484A4 4 0 0 1 18 18"/></svg>'
    ),
    "check-circle": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24"'
        ' fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>'
        '<path d="m9 11 3 3L22 4"/></svg>'
    ),
    "x-circle": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24"'
        ' fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/>'
        '<path d="m15 9-6 6"/><path d="m9 9 6 6"/></svg>'
    ),
    "wifi": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24"'
        ' fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M5 12.55a11 11 0 0 1 14.08 0"/>'
        '<path d="M1.42 9a16 16 0 0 1 21.16 0"/>'
        '<path d="M8.53 16.11a6 6 0 0 1 6.95 0"/>'
        '<circle cx="12" cy="20" r="1" fill="{c}" stroke="{c}"/></svg>'
    ),
    "wifi-off": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24"'
        ' fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M1 6C5 2 19 2 23 6"/><path d="m1 1 22 22"/>'
        '<path d="M16.72 11.06A10.94 10.94 0 0 1 19 12.55"/>'
        '<path d="M5 12.55a10.94 10.94 0 0 1 5.17-2.39"/>'
        '<path d="M10.71 5.05A16 16 0 0 1 22.56 9"/>'
        '<path d="M1.42 9a15.91 15.91 0 0 1 4.7-2.88"/>'
        '<path d="M8.53 16.11a6 6 0 0 1 6.95 0"/>'
        '<circle cx="12" cy="20" r="1" fill="{c}" stroke="{c}"/></svg>'
    ),
    "alert-triangle": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24"'
        ' fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/>'
        '<path d="M12 9v4"/><path d="M12 17h.01"/></svg>'
    ),
    "bar-chart-2": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24"'
        ' fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<line x1="18" x2="18" y1="20" y2="10"/>'
        '<line x1="12" x2="12" y1="20" y2="4"/>'
        '<line x1="6" x2="6" y1="20" y2="14"/></svg>'
    ),
    "info": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24"'
        ' fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/>'
        '<path d="M12 16v-4"/><path d="M12 8h.01"/></svg>'
    ),
    "zap": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24"'
        ' fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7'
        'a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/></svg>'
    ),
    "file-text": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24"'
        ' fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/>'
        '<path d="M14 2v4a2 2 0 0 0 2 2h4"/>'
        '<line x1="16" x2="8" y1="13" y2="13"/>'
        '<line x1="16" x2="8" y1="17" y2="17"/>'
        '<line x1="10" x2="8" y1="9" y2="9"/></svg>'
    ),
    "message-square": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24"'
        ' fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>'
    ),
    "search": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24"'
        ' fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="11" cy="11" r="8"/>'
        '<path d="m21 21-4.3-4.3"/></svg>'
    ),
    "shield": (
        '<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 24 24"'
        ' fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6'
        'a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5'
        'a1 1 0 0 1 1 1z"/></svg>'
    ),
}


def icon(name: str, size: int = 18, color: str = "currentColor") -> str:
    svg = _ICONS.get(name, "")
    return svg.replace("{s}", str(size)).replace("{c}", color)


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    # Brand
    st.markdown(
        f"""
        <div style="display:flex;align-items:center;gap:10px;padding-bottom:20px;
                    border-bottom:1px solid #E5E7EB;margin-bottom:20px;">
          <div style="background:linear-gradient(135deg,#10B981,#34D399);width:40px;height:40px;
                      border-radius:10px;display:flex;align-items:center;justify-content:center;
                      box-shadow:0 4px 10px rgba(16,185,129,0.35);">
            {icon("brain", 22, "#fff")}
          </div>
          <div>
            <div style="font-weight:800;font-size:15px;color:#111827;line-height:1.2;">Hallucination</div>
            <div style="font-weight:800;font-size:15px;color:#10B981;line-height:1.2;">Detector</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # API Status
    st.markdown(
        f'<div style="font-size:11px;font-weight:700;text-transform:uppercase;'
        f'letter-spacing:0.8px;color:#6B7280;margin-bottom:10px;display:flex;align-items:center;gap:6px;">'
        f'{icon("wifi", 13, "#6B7280")} API Status</div>',
        unsafe_allow_html=True,
    )
    try:
        health = requests.get(f"{API_BASE}/health", timeout=3)
        status = health.json().get("status", "unknown")
        if status == "ok":
            st.markdown(
                f"""<div style="display:flex;align-items:center;gap:8px;background:#ECFDF5;
                               border:1px solid #A7F3D0;border-radius:10px;padding:10px 14px;">
                  {icon("check-circle", 16, "#059669")}
                  <span style="font-size:13px;font-weight:600;color:#059669;">Connected</span>
                </div>""",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"""<div style="display:flex;align-items:center;gap:8px;background:#FFFBEB;
                               border:1px solid #FDE68A;border-radius:10px;padding:10px 14px;">
                  {icon("alert-triangle", 16, "#D97706")}
                  <span style="font-size:13px;font-weight:600;color:#D97706;">Status: {status}</span>
                </div>""",
                unsafe_allow_html=True,
            )
    except Exception:
        st.markdown(
            f"""<div style="display:flex;align-items:center;gap:8px;background:#FEF2F2;
                           border:1px solid #FECACA;border-radius:10px;padding:10px 14px;">
              {icon("wifi-off", 16, "#DC2626")}
              <span style="font-size:13px;font-weight:600;color:#DC2626;">Offline</span>
            </div>
            <div style="font-size:12px;color:#9CA3AF;margin-top:8px;padding:0 4px;">
              Run <code style="background:#E5E7EB;border-radius:4px;padding:2px 6px;
                               font-size:11px;">scripts/api.sh</code> to start
            </div>""",
            unsafe_allow_html=True,
        )

    st.markdown(
        "<div style='margin:24px 0;border-top:1px solid #E5E7EB;'></div>",
        unsafe_allow_html=True,
    )

    # How it works
    st.markdown(
        f'<div style="font-size:11px;font-weight:700;text-transform:uppercase;'
        f'letter-spacing:0.8px;color:#6B7280;margin-bottom:14px;display:flex;align-items:center;gap:6px;">'
        f'{icon("info", 13, "#6B7280")} How it works</div>',
        unsafe_allow_html=True,
    )
    for ic, col, title, desc in [
        ("zap",         "#10B981", "NLI Analysis",       "Runs Natural Language Inference on context vs. answer"),
        ("bar-chart-2", "#6366F1", "Semantic Similarity", "Computes embedding-level cosine similarity"),
        ("shield",      "#F59E0B", "Fusion Score",        "Combines signals to produce the final verdict"),
    ]:
        st.markdown(
            f"""<div style="display:flex;align-items:flex-start;gap:12px;margin-bottom:14px;">
              <div style="width:30px;height:30px;border-radius:8px;background:{col}1a;
                          display:flex;align-items:center;justify-content:center;flex-shrink:0;">
                {icon(ic, 15, col)}
              </div>
              <div>
                <div style="font-size:13px;font-weight:600;color:#111827;">{title}</div>
                <div style="font-size:12px;color:#6B7280;line-height:1.5;">{desc}</div>
              </div>
            </div>""",
            unsafe_allow_html=True,
        )


# ── Main Content ───────────────────────────────────────────────────────────────
# Header
st.markdown(
    f"""
    <div style="margin-bottom:28px;">
      <div style="display:flex;align-items:center;gap:14px;">
        <div style="background:linear-gradient(135deg,#10B981,#34D399);width:52px;height:52px;
                    border-radius:14px;display:flex;align-items:center;justify-content:center;
                    box-shadow:0 4px 16px rgba(16,185,129,0.35);flex-shrink:0;">
          {icon("search", 26, "#fff")}
        </div>
        <div>
          <h1 style="font-size:26px;font-weight:800;color:#111827;margin:0;
                     line-height:1.2;letter-spacing:-0.5px;">LLM Hallucination Detector</h1>
          <p style="font-size:14px;color:#6B7280;margin:0;margin-top:3px;">
            Verify whether an AI-generated answer is grounded in the provided context
          </p>
        </div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Input columns
col1, col2 = st.columns(2, gap="medium")

with col1:
    st.markdown(
        f"""<div style="display:flex;align-items:center;gap:7px;margin-bottom:6px;">
          {icon("file-text", 15, "#10B981")}
          <span style="font-size:13px;font-weight:700;color:#111827;
                       text-transform:uppercase;letter-spacing:0.5px;">Source Context</span>
        </div>""",
        unsafe_allow_html=True,
    )
    context = st.text_area(
        label="context_input",
        height=210,
        placeholder="Paste the reference text or question that the answer should be based on…",
        label_visibility="collapsed",
    )

with col2:
    st.markdown(
        f"""<div style="display:flex;align-items:center;gap:7px;margin-bottom:6px;">
          {icon("message-square", 15, "#10B981")}
          <span style="font-size:13px;font-weight:700;color:#111827;
                       text-transform:uppercase;letter-spacing:0.5px;">Generated Answer</span>
        </div>""",
        unsafe_allow_html=True,
    )
    answer = st.text_area(
        label="answer_input",
        height=210,
        placeholder="Paste the LLM-generated answer to verify against the context…",
        label_visibility="collapsed",
    )

st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)

# Submit button — constrained width
btn_col, _ = st.columns([1, 2])
with btn_col:
    submitted = st.button("Analyze for Hallucination", type="primary")

st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

# ── Results ────────────────────────────────────────────────────────────────────
if submitted:
    if not context.strip() or not answer.strip():
        st.markdown(
            f"""<div style="display:flex;align-items:center;gap:10px;background:#FEF2F2;
                           border:1.5px solid #FECACA;border-radius:10px;padding:14px 18px;">
              {icon("alert-triangle", 18, "#DC2626")}
              <span style="font-size:14px;font-weight:500;color:#DC2626;">
                Both <strong>Context</strong> and <strong>Answer</strong> fields are required.
              </span>
            </div>""",
            unsafe_allow_html=True,
        )
    else:
        with st.spinner("Analyzing…"):
            try:
                response = requests.post(
                    f"{API_BASE}/predict",
                    json={"context": context, "answer": answer},
                    timeout=120,
                )
                if response.status_code != 200:
                    st.markdown(
                        f"""<div style="display:flex;align-items:center;gap:10px;background:#FEF2F2;
                                       border:1.5px solid #FECACA;border-radius:10px;padding:14px 18px;">
                          {icon("x-circle", 18, "#DC2626")}
                          <span style="font-size:14px;font-weight:500;color:#DC2626;">
                            API error ({response.status_code}): {response.text}
                          </span>
                        </div>""",
                        unsafe_allow_html=True,
                    )
                else:
                    result      = response.json()
                    label       = result["label"]
                    confidence  = float(result["confidence"])
                    similarity  = float(result["similarity"])
                    nli         = result["nli_result"]

                    is_hall = label == "hallucination"

                    card_bg      = "#FEF9F9"  if is_hall else "#F0FDF9"
                    card_border  = "#FECACA"  if is_hall else "#A7F3D0"
                    badge_bg     = "#FEE2E2"  if is_hall else "#D1FAE5"
                    badge_color  = "#DC2626"  if is_hall else "#059669"
                    verdict_icon = "x-circle" if is_hall else "check-circle"
                    verdict_txt  = "Hallucination Detected" if is_hall else "Answer is Grounded"
                    conf_color   = "#EF4444"  if is_hall else "#10B981"
                    sim_color    = "#10B981"  if similarity >= 0.5 else "#F59E0B"

                    conf_pct = min(100, int(confidence * 100))
                    sim_pct  = min(100, int(similarity * 100))

                    # NLI values — handle both lower and upper case keys
                    def _nli(d, *keys):
                        for k in keys:
                            if k in d:
                                return float(d[k])
                        return 0.0

                    entail  = _nli(nli, "entailment",   "ENTAILMENT")
                    neutral = _nli(nli, "neutral",      "NEUTRAL")
                    contra  = _nli(nli, "contradiction", "CONTRADICTION")

                    st.markdown(
                        f"""
<div style="background:{card_bg};border:1.5px solid {card_border};border-radius:16px;
            padding:28px 32px;margin-top:4px;">

  <!-- Verdict row -->
  <div style="display:flex;align-items:center;justify-content:space-between;
              margin-bottom:26px;flex-wrap:wrap;gap:16px;">
    <div>
      <div style="font-size:11px;font-weight:700;text-transform:uppercase;
                  letter-spacing:0.8px;color:#6B7280;margin-bottom:8px;">Verdict</div>
      <div style="display:inline-flex;align-items:center;gap:8px;padding:10px 20px;
                  border-radius:999px;background:{badge_bg};">
        {icon(verdict_icon, 18, badge_color)}
        <span style="font-size:15px;font-weight:700;color:{badge_color};">{verdict_txt}</span>
      </div>
    </div>
    <div style="text-align:right;">
      <div style="font-size:11px;font-weight:700;text-transform:uppercase;
                  letter-spacing:0.8px;color:#6B7280;margin-bottom:4px;">Confidence</div>
      <div style="font-size:40px;font-weight:800;color:{conf_color};line-height:1;
                  letter-spacing:-1px;">{conf_pct}<span style="font-size:22px;">%</span></div>
    </div>
  </div>

  <!-- Score bars -->
  <div style="margin-bottom:24px;">
    <div style="font-size:11px;font-weight:700;text-transform:uppercase;
                letter-spacing:0.8px;color:#6B7280;margin-bottom:14px;">Score Breakdown</div>

    <div style="display:flex;align-items:center;gap:12px;margin-bottom:12px;">
      <div style="width:120px;font-size:12px;font-weight:600;color:#374151;flex-shrink:0;">Confidence</div>
      <div style="flex:1;height:8px;background:#E5E7EB;border-radius:999px;overflow:hidden;">
        <div style="width:{conf_pct}%;height:100%;background:{conf_color};border-radius:999px;"></div>
      </div>
      <div style="width:48px;font-size:13px;font-weight:700;color:#111827;text-align:right;">
        {confidence:.3f}
      </div>
    </div>

    <div style="display:flex;align-items:center;gap:12px;">
      <div style="width:120px;font-size:12px;font-weight:600;color:#374151;flex-shrink:0;">Similarity</div>
      <div style="flex:1;height:8px;background:#E5E7EB;border-radius:999px;overflow:hidden;">
        <div style="width:{sim_pct}%;height:100%;background:{sim_color};border-radius:999px;"></div>
      </div>
      <div style="width:48px;font-size:13px;font-weight:700;color:#111827;text-align:right;">
        {similarity:.3f}
      </div>
    </div>
  </div>

  <!-- NLI Grid -->
  <div>
    <div style="font-size:11px;font-weight:700;text-transform:uppercase;
                letter-spacing:0.8px;color:#6B7280;margin-bottom:12px;
                display:flex;align-items:center;gap:6px;">
      {icon("bar-chart-2", 13, "#6B7280")} NLI Scores
    </div>
    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;">
      <div style="background:#ECFDF5;border:1px solid #A7F3D0;border-radius:12px;
                  padding:16px;text-align:center;">
        <div style="font-size:10px;font-weight:700;text-transform:uppercase;
                    letter-spacing:0.7px;color:#059669;margin-bottom:6px;">Entailment</div>
        <div style="font-size:24px;font-weight:800;color:#111827;">{entail:.3f}</div>
      </div>
      <div style="background:#F3F4F6;border:1px solid #E5E7EB;border-radius:12px;
                  padding:16px;text-align:center;">
        <div style="font-size:10px;font-weight:700;text-transform:uppercase;
                    letter-spacing:0.7px;color:#6B7280;margin-bottom:6px;">Neutral</div>
        <div style="font-size:24px;font-weight:800;color:#111827;">{neutral:.3f}</div>
      </div>
      <div style="background:#FEF2F2;border:1px solid #FECACA;border-radius:12px;
                  padding:16px;text-align:center;">
        <div style="font-size:10px;font-weight:700;text-transform:uppercase;
                    letter-spacing:0.7px;color:#DC2626;margin-bottom:6px;">Contradiction</div>
        <div style="font-size:24px;font-weight:800;color:#111827;">{contra:.3f}</div>
      </div>
    </div>
  </div>

</div>
                        """,
                        unsafe_allow_html=True,
                    )
            except requests.RequestException as exc:
                st.markdown(
                    f"""<div style="display:flex;align-items:center;gap:10px;background:#FEF2F2;
                                   border:1.5px solid #FECACA;border-radius:10px;padding:14px 18px;">
                      {icon("wifi-off", 18, "#DC2626")}
                      <span style="font-size:14px;font-weight:500;color:#DC2626;">
                        Could not connect to API: {exc}
                      </span>
                    </div>""",
                    unsafe_allow_html=True,
                )
