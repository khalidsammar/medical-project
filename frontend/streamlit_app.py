import streamlit as st
import requests

API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="MedAI Dashboard",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGES = ["Accueil", "Symptômes", "Diagnostic", "Synthèse", "Revue médecin", "Rapport"]

defaults = {
    "thread_id": None,
    "current_question": None,
    "status": "idle",
    "page": "Accueil",
    "report_text": None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# =========================================================
# THEME — dark navy / amber / teal, glassmorphism
# =========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    --bg: #0b1020;
    --bg-soft: #121a30;
    --accent: #ff8a3d;
    --accent2: #14e0c4;
    --text: #e8ecf7;
    --muted: #7c87a8;
}

html, body, [class*="css"] { font-family: 'Space Grotesk', sans-serif; color: var(--text); }
.stApp { background: radial-gradient(circle at 20% -10%, #1a2240 0%, #0b1020 55%); }

@keyframes glow {
    0%,100% { box-shadow: 0 0 18px rgba(255,138,61,0.25); }
    50%     { box-shadow: 0 0 32px rgba(20,224,196,0.35); }
}
@keyframes slideIn { from {opacity:0; transform: translateX(-14px);} to {opacity:1; transform: translateX(0);} }
@keyframes popIn { from {opacity:0; transform: scale(0.92);} to {opacity:1; transform: scale(1);} }
@keyframes blink { 0%,100% {opacity:1;} 50% {opacity:0.3;} }
@keyframes scan { 0% {transform: translateX(-100%);} 100% {transform: translateX(220%);} }

/* top banner */
.banner {
    border-radius: 22px;
    padding: 1.6rem 2rem;
    background: linear-gradient(135deg, #14e0c422, #ff8a3d22);
    border: 1px solid #ffffff14;
    backdrop-filter: blur(8px);
    margin-bottom: 1.6rem;
    animation: popIn 0.5s ease, glow 4s infinite;
    position: relative; overflow:hidden;
}
.banner::after {
    content:''; position:absolute; top:0; left:0; width:30%; height:100%;
    background: linear-gradient(90deg, transparent, #ffffff15, transparent);
    animation: scan 3.5s infinite;
}
.banner h1 { font-size: 1.9rem; margin:0; color: var(--text); letter-spacing: -0.5px; }
.banner span.tag { color: var(--accent2); font-family:'JetBrains Mono', monospace; font-size:0.85rem; }

/* glass cards */
.gcard {
    background: var(--bg-soft);
    border: 1px solid #ffffff10;
    border-radius: 18px;
    padding: 1.5rem 1.7rem;
    margin-bottom: 1.2rem;
    animation: slideIn 0.4s ease;
}
.gcard h4 { margin-top:0; color: var(--accent2); font-weight:600; }

/* nav pills (sidebar) */
.nav-pill {
    padding: 0.55rem 1rem; border-radius: 10px; margin-bottom: 0.4rem;
    font-family:'JetBrains Mono', monospace; font-size:0.82rem;
    border: 1px solid transparent; color: var(--muted);
}
.nav-pill.current { background: linear-gradient(90deg, #ff8a3d33, #14e0c422); color: var(--accent2); border-color: #14e0c455; }
.nav-pill.done { color: var(--accent); }

/* status chip */
.chip { display:inline-block; padding:0.3rem 0.9rem; border-radius:8px; font-family:'JetBrains Mono', monospace; font-size:0.78rem; background:#14e0c422; color:var(--accent2); border:1px solid #14e0c455; }

/* agent message — terminal style */
.term {
    background: #060912; border: 1px solid #ffffff12; border-radius: 12px;
    padding: 1rem 1.2rem; font-family:'JetBrains Mono', monospace; font-size:0.9rem;
    color: var(--accent2); animation: slideIn 0.4s ease;
}
.term .cursor { display:inline-block; width:8px; height:1em; background:var(--accent); margin-left:4px; animation: blink 1s infinite; vertical-align:middle; }

/* loading pulse bars */
.pulsebars { display:flex; gap:5px; align-items:flex-end; height:26px; margin: 0.6rem 0; }
.pulsebars div { width:5px; background: linear-gradient(180deg, var(--accent), var(--accent2)); border-radius:3px; animation: barPulse 1s infinite ease-in-out; }
@keyframes barPulse { 0%,100% { height: 6px; } 50% { height: 24px; } }
.pulsebars div:nth-child(1){ animation-delay: 0s; }
.pulsebars div:nth-child(2){ animation-delay: 0.12s; }
.pulsebars div:nth-child(3){ animation-delay: 0.24s; }
.pulsebars div:nth-child(4){ animation-delay: 0.36s; }
.pulsebars div:nth-child(5){ animation-delay: 0.48s; }

/* progress ring stat */
.stat-row { display:flex; gap:1rem; flex-wrap:wrap; margin-bottom:1.4rem; }
.stat-box {
    flex:1; min-width:140px; background: var(--bg-soft); border:1px solid #ffffff10;
    border-radius:14px; padding:1rem 1.2rem; animation: popIn 0.4s ease;
}
.stat-box .label { color:var(--muted); font-size:0.75rem; font-family:'JetBrains Mono', monospace; }
.stat-box .value { font-size:1.4rem; font-weight:700; color: var(--text); margin-top:2px; }

/* buttons */
.stButton > button {
    background: linear-gradient(135deg, var(--accent), #ff6a3d) !important;
    color: #0b1020 !important; border: none !important; border-radius: 10px !important;
    font-weight:700 !important; font-family:'Space Grotesk', sans-serif !important;
    transition: all 0.18s ease !important;
}
.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 8px 20px rgba(255,138,61,0.35); }

/* text inputs */
textarea, input { background: #060912 !important; color: var(--text) !important; border-radius: 10px !important; border: 1px solid #ffffff18 !important; }

section[data-testid="stSidebar"] { background: #080c18; border-right: 1px solid #ffffff10; }
</style>
""", unsafe_allow_html=True)


def pulse_loader():
    st.markdown("""
    <div class="pulsebars"><div></div><div></div><div></div><div></div><div></div></div>
    """, unsafe_allow_html=True)


def page_idx(name):
    return PAGES.index(name)


# =========================================================
# SIDEBAR NAV
# =========================================================
with st.sidebar:
    st.markdown("### 🧬 MedAI")
    st.markdown('<span class="chip">' + st.session_state.status + '</span>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    for p in PAGES:
        cls = "current" if p == st.session_state.page else ("done" if page_idx(p) < page_idx(st.session_state.page) else "")
        disabled = page_idx(p) > page_idx(st.session_state.page) and st.session_state.thread_id is None and p != "Accueil"
        if st.button(f"› {p}", key=f"nav_{p}", use_container_width=True, disabled=disabled):
            st.session_state.page = p
            st.rerun()

    st.markdown("---")
    st.caption(f"Thread: `{st.session_state.thread_id or '—'}`")
    if st.button("🗑️ Réinitialiser", use_container_width=True):
        for k in defaults:
            st.session_state[k] = defaults[k]
        st.rerun()

# =========================================================
# BANNER
# =========================================================
st.markdown(f"""
<div class="banner">
    <h1>🧬 MedAI Dashboard</h1>
    <span class="tag">// {st.session_state.page.lower()} — pipeline multi-agents</span>
</div>
""", unsafe_allow_html=True)

# stat row
c1, c2, c3 = st.columns(3)
for col, label, value in zip(
    [c1, c2, c3],
    ["ÉTAPE ACTUELLE", "STATUT SESSION", "THREAD"],
    [st.session_state.page, st.session_state.status, (st.session_state.thread_id or "—")[:12]]
):
    with col:
        st.markdown(f"""
        <div class="stat-box"><div class="label">{label}</div><div class="value">{value}</div></div>
        """, unsafe_allow_html=True)

page = st.session_state.page

# =========================================================
# ACCUEIL
# =========================================================
if page == "Accueil":
    st.markdown("""
    <div class="gcard">
        <h4>Bienvenue</h4>
        <p style="color:var(--muted)">Ce pipeline orchestre plusieurs agents IA : recueil des symptômes, dialogue diagnostique, synthèse clinique, revue par un médecin et génération du rapport final. Lancez une consultation pour commencer.</p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("→ Aller à Symptômes"):
        st.session_state.page = "Symptômes"
        st.rerun()

# =========================================================
# SYMPTÔMES
# =========================================================
elif page == "Symptômes":
    st.markdown('<div class="gcard"><h4>📋 Décrivez vos symptômes</h4>', unsafe_allow_html=True)
    initial_case = st.text_area("", placeholder="Ex : toux persistante, fatigue, fièvre légère depuis 2 jours...", height=140, label_visibility="collapsed")
    launch = st.button("🚀 Lancer la consultation")
    st.markdown('</div>', unsafe_allow_html=True)

    if launch:
        if not initial_case.strip():
            st.warning("⚠️ Merci de décrire vos symptômes.")
        else:
            ph = st.empty()
            with ph.container():
                st.markdown('<div class="gcard">', unsafe_allow_html=True)
                pulse_loader()
                st.markdown('</div>', unsafe_allow_html=True)
            try:
                response = requests.post(f"{API_URL}/sessions/start", json={"patient_initial_case": initial_case})
                ph.empty()
                if response.status_code == 200:
                    data = response.json()
                    st.session_state.thread_id = data["thread_id"]
                    st.session_state.current_question = data.get("question")
                    st.session_state.status = data["status"]
                    st.session_state.page = "Diagnostic"
                    st.rerun()
                else:
                    st.error("❌ Erreur lors du démarrage")
            except requests.exceptions.ConnectionError:
                ph.empty()
                st.error(f"🔌 Impossible de contacter l'API ({API_URL}).")

# =========================================================
# DIAGNOSTIC
# =========================================================
elif page == "Diagnostic":
    st.markdown('<div class="gcard"><h4>💬 Dialogue diagnostique</h4>', unsafe_allow_html=True)

    if not st.session_state.thread_id:
        st.info("Démarrez d'abord une consultation dans l'onglet Symptômes.")
    elif st.session_state.current_question:
        st.markdown(f"""
        <div class="term">agent@medai:~$ {st.session_state.current_question}<span class="cursor"></span></div>
        """, unsafe_allow_html=True)
        answer = st.text_input("", placeholder="> votre réponse...", label_visibility="collapsed")
        send = st.button("📤 Envoyer")
    else:
        st.success("✅ Dialogue terminé.")
        send = False
        if st.button("→ Aller à Synthèse"):
            st.session_state.page = "Synthèse"
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

    if st.session_state.thread_id and st.session_state.current_question and send:
        ph = st.empty()
        with ph.container():
            st.markdown('<div class="gcard">', unsafe_allow_html=True)
            pulse_loader()
            st.markdown('</div>', unsafe_allow_html=True)
        try:
            response = requests.post(f"{API_URL}/consultation/answer", json={"thread_id": st.session_state.thread_id, "answer": answer})
            ph.empty()
            if response.status_code == 200:
                data = response.json()
                st.session_state.current_question = data.get("question")
                st.session_state.status = data["status"]
                if not data.get("question"):
                    st.session_state.page = "Synthèse"
                st.rerun()
            else:
                st.error("❌ Erreur lors de l'envoi")
        except requests.exceptions.ConnectionError:
            ph.empty()
            st.error("🔌 Connexion à l'API impossible.")

# =========================================================
# SYNTHÈSE
# =========================================================
elif page == "Synthèse":
    st.markdown('<div class="gcard"><h4>🧠 Synthèse clinique</h4>', unsafe_allow_html=True)

    if not st.session_state.thread_id:
        st.info("Aucune session active.")
    else:
        try:
            response = requests.get(f"{API_URL}/consultation/{st.session_state.thread_id}")
            if response.status_code == 200:
                data = response.json()
                if data.get("diagnostic_summary"):
                    st.markdown("**Résumé clinique**")
                    st.write(data["diagnostic_summary"])
                if data.get("interim_care"):
                    st.markdown("**Recommandation intermédiaire**")
                    st.write(data["interim_care"])
                if not data.get("diagnostic_summary") and not data.get("interim_care"):
                    st.caption("En attente de synthèse...")
            else:
                st.warning("⏳ Synthèse non disponible.")
        except requests.exceptions.ConnectionError:
            st.error("🔌 Connexion à l'API impossible.")

    st.markdown('</div>', unsafe_allow_html=True)
    if st.session_state.thread_id and st.button("→ Aller à Revue médecin"):
        st.session_state.page = "Revue médecin"
        st.rerun()

# =========================================================
# REVUE MÉDECIN
# =========================================================
elif page == "Revue médecin":
    st.markdown('<div class="gcard"><h4>👨‍⚕️ Revue médecin</h4>', unsafe_allow_html=True)

    if not st.session_state.thread_id:
        st.info("Aucune session active.")
    else:
        treatment = st.text_area("Traitement proposé", height=100)
        notes = st.text_area("Notes du médecin", height=100)
        validate = st.button("✅ Valider la revue")

    st.markdown('</div>', unsafe_allow_html=True)

    if st.session_state.thread_id and validate:
        ph = st.empty()
        with ph.container():
            st.markdown('<div class="gcard">', unsafe_allow_html=True)
            pulse_loader()
            st.markdown('</div>', unsafe_allow_html=True)
        try:
            response = requests.post(f"{API_URL}/consultation/physician_review", json={
                "thread_id": st.session_state.thread_id, "treatment": treatment, "notes": notes
            })
            ph.empty()
            if response.status_code == 200:
                st.session_state.page = "Rapport"
                st.balloons()
                st.rerun()
            else:
                st.error("❌ Erreur lors de l'enregistrement")
        except requests.exceptions.ConnectionError:
            ph.empty()
            st.error("🔌 Connexion à l'API impossible.")

# =========================================================
# RAPPORT
# =========================================================
elif page == "Rapport":
    st.markdown('<div class="gcard"><h4>📑 Rapport final</h4>', unsafe_allow_html=True)

    if not st.session_state.thread_id:
        st.info("Aucune session active.")
    else:
        if st.session_state.report_text is None:
            ph = st.empty()
            with ph.container():
                pulse_loader()
            try:
                response = requests.get(f"{API_URL}/consultation/{st.session_state.thread_id}/report")
                ph.empty()
                if response.status_code == 200:
                    st.session_state.report_text = response.json()["report"]
                else:
                    st.warning("⏳ Rapport non disponible pour le moment.")
            except requests.exceptions.ConnectionError:
                ph.empty()
                st.error("🔌 Connexion à l'API impossible.")

        if st.session_state.report_text:
            st.text_area("", st.session_state.report_text, height=400, label_visibility="collapsed")
            st.download_button("⬇️ Télécharger", st.session_state.report_text, file_name="rapport_medical.txt")

    st.markdown('</div>', unsafe_allow_html=True)