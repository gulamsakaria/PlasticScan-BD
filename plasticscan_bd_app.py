"""
PlasticScan BD - AI-Powered Plastic Detection & Reward System
Prototype using Streamlit + Google Gemini AI
Run: streamlit run plasticscan_bd_app.py
Install: pip install streamlit google-generativeai pillow
"""

import streamlit as st
try:
    import google.generativeai as genai
except ImportError:
    genai = None
from PIL import Image
import io
import json
import os
import base64
import requests
from datetime import datetime

APP_ERROR_MESSAGE = "তোমার একটি সমস্যা হয়েছে।"

# ─── CONFIG ───────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PlasticScan BD 🌿",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── CUSTOM CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1B6B3A, #2ECC71);
        padding: 2rem;
        border-radius: 12px;
        text-align: center;
        margin-bottom: 2rem;
        color: white;
    }
    .point-card {
        background: linear-gradient(135deg, #27AE60, #1B6B3A);
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        color: white;
        margin-bottom: 1rem;
    }
    .detection-result {
        background: #E8F5E9;
        border-left: 5px solid #1B6B3A;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    .reward-item {
        background: #FFF9C4;
        border: 1px solid #F9A825;
        padding: 0.8rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        display: flex;
        justify-content: space-between;
    }
    .leaderboard-row {
        background: #F1F8E9;
        padding: 0.6rem 1rem;
        border-radius: 6px;
        margin: 0.3rem 0;
        display: flex;
        justify-content: space-between;
    }
    .stButton>button {
        background-color: #1B6B3A;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 0.5rem 2rem;
        font-size: 1rem;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #145A30;
    }
</style>
""", unsafe_allow_html=True)

# ─── SESSION STATE INIT ───────────────────────────────────────────────────────
if "points" not in st.session_state:
    st.session_state.points = 0
if "scan_history" not in st.session_state:
    st.session_state.scan_history = []
if "leaderboard" not in st.session_state:
    st.session_state.leaderboard = [
        {"name": "Rahim (Barishal)", "points": 320},
        {"name": "Fatema (Khulna)", "points": 275},
        {"name": "Karim (Sylhet)", "points": 210},
        {"name": "Nusrat (Comilla)", "points": 180},
        {"name": "You", "points": 0},
    ]
if "api_key_set" not in st.session_state:
    st.session_state.api_key_set = False


def get_gemini_api_key():
    """Read the Gemini API key from Streamlit secrets or environment."""
    try:
        key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        key = ""
    return (key or os.getenv("GEMINI_API_KEY", "")).strip()

# ─── PLASTIC TYPES & POINTS ───────────────────────────────────────────────────
PLASTIC_POINTS = {
    "PET Bottle (পানির বোতল)": 10,
    "HDPE Container (প্লাস্টিক পাত্র)": 8,
    "PVC Item (PVC পণ্য)": 6,
    "Polybag / Wrapper (পলিব্যাগ)": 5,
    "Styrofoam (থার্মোকল)": 7,
    "Mixed Plastic (মিশ্র প্লাস্টিক)": 4,
    "Electronic Waste (ই-বর্জ্য)": 15,
    "Not Plastic (প্লাস্টিক নয়)": 0,
}

REWARDS = [
    {"name": "Free Mobile Recharge (৳50)", "points": 100},
    {"name": "Local Shop Voucher (৳100)", "points": 200},
    {"name": "Rickshaw Ride Credit", "points": 80},
    {"name": "Seed Pack for Kitchen Garden", "points": 60},
    {"name": "School Supplies Kit", "points": 150},
    {"name": "Certificate of Recognition", "points": 50},
]

# ─── GEMINI AI SCAN FUNCTION ──────────────────────────────────────────────────
def scan_plastic_with_gemini(image, api_key):
    """Use Gemini Vision to detect plastic type in image"""
    prompt = """
    You are an AI assistant for PlasticScan BD — a plastic waste detection system in rural Bangladesh.
    
    Analyze this image and detect if there is any plastic waste.
    
    Respond ONLY in this exact JSON format (no extra text):
    {
        "plastic_detected": true or false,
        "plastic_type": "one of: PET Bottle, HDPE Container, PVC Item, Polybag / Wrapper, Styrofoam, Mixed Plastic, Electronic Waste, Not Plastic",
        "confidence": "High / Medium / Low",
        "description_en": "brief description in English (max 2 sentences)",
        "description_bn": "brief description in Bengali (max 2 sentences)",
        "environmental_tip_en": "one eco tip in English",
        "environmental_tip_bn": "one eco tip in Bengali",
        "recyclable": true or false
    }
    """

    img_bytes = io.BytesIO()
    image.save(img_bytes, format='JPEG')
    encoded_image = base64.b64encode(img_bytes.getvalue()).decode("utf-8")

    response = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}",
        json={
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {
                        "inline_data": {
                            "mime_type": "image/jpeg",
                            "data": encoded_image,
                        }
                    },
                ]
            }]
        },
        timeout=45,
    )
    response.raise_for_status()
    data = response.json()
    raw = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    # Remove markdown code blocks if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())


# ─── SIDEBAR ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Setup")
    api_key = get_gemini_api_key()
    st.session_state.api_key_set = bool(api_key)
    st.caption("AI scan configuration is loaded separately. Demo Mode is always available.")

    st.divider()

    # Points card
    st.markdown(f"""
    <div class="point-card">
        <h2>🏆 {st.session_state.points}</h2>
        <p>Your Total Points</p>
        <p>তোমার মোট পয়েন্ট</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 📊 Leaderboard")
    for i, user in enumerate(sorted(st.session_state.leaderboard, key=lambda x: x["points"], reverse=True)[:5]):
        medal = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"][i]
        pts = user["points"] if user["name"] != "You" else st.session_state.points
        st.markdown(f"{medal} **{user['name']}** — {pts} pts")

    st.divider()
    st.markdown("### 📈 Your Stats")
    st.metric("Scans Done", len(st.session_state.scan_history))
    plastics_found = sum(1 for s in st.session_state.scan_history if s.get("plastic_detected"))
    st.metric("Plastics Found", plastics_found)

# ─── MAIN UI ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>♻️ PlasticScan BD</h1>
    <p style="font-size:1.2rem">AI দিয়ে প্লাস্টিক চেনাও — পয়েন্ট কামাও — পরিবেশ বাঁচাও!</p>
    <p><i>Scan Plastic • Earn Points • Save Environment</i></p>
    <small>#GenerationRestoration | Climate Camp 2026</small>
</div>
""", unsafe_allow_html=True)

# ─── TABS ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["📷 Scan Plastic", "🎁 Rewards", "📜 My History", "ℹ️ About"])

# ── TAB 1: SCAN ───────────────────────────────────────────────────────────────
with tab1:
    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("### 📸 Upload Plastic Image")
        st.markdown("*যে প্লাস্টিক খুঁজে পেয়েছো তার ছবি তুলে আপলোড করো*")

        uploaded_file = st.file_uploader(
            "Choose image / ছবি বেছে নিন",
            type=["jpg", "jpeg", "png"],
            help="Take a photo of plastic waste you found and upload it!"
        )

        # Demo mode
        st.markdown("---")
        st.markdown("**Or try Demo Mode:**")
        demo_plastic = st.selectbox(
            "Simulate a plastic type / একটি প্লাস্টিক বেছে নিন",
            ["-- Select --"] + list(PLASTIC_POINTS.keys())
        )

    with col2:
        if uploaded_file:
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_container_width=True)

        if uploaded_file and st.button("🔍 Scan with AI / AI দিয়ে স্ক্যান করো"):
            if not st.session_state.api_key_set:
                st.error(APP_ERROR_MESSAGE)
            else:
                with st.spinner("🤖 AI is analyzing the image... / AI বিশ্লেষণ করছে..."):
                    try:
                        result = scan_plastic_with_gemini(image, api_key)

                        plastic_key = None
                        for key in PLASTIC_POINTS:
                            if any(word.lower() in result["plastic_type"].lower()
                                   for word in key.split(" ") if len(word) > 2):
                                plastic_key = key
                                break
                        if not plastic_key:
                            plastic_key = "Mixed Plastic (মিশ্র প্লাস্টিক)"

                        points_earned = PLASTIC_POINTS.get(plastic_key, 4) if result["plastic_detected"] else 0

                        if result["plastic_detected"]:
                            st.balloons()
                            st.markdown(f"""
                            <div class="detection-result">
                                <h3>✅ Plastic Detected! / প্লাস্টিক পাওয়া গেছে!</h3>
                                <b>Type:</b> {plastic_key}<br>
                                <b>Confidence:</b> {result['confidence']}<br>
                                <b>Points Earned:</b> +{points_earned} 🏆<br>
                                <b>Recyclable:</b> {'Yes ✅' if result['recyclable'] else 'No ❌'}<br><br>
                                <b>Description:</b> {result['description_en']}<br>
                                <i>{result['description_bn']}</i><br><br>
                                <b>Eco Tip:</b> 🌱 {result['environmental_tip_en']}<br>
                                <i>{result['environmental_tip_bn']}</i>
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.info("🔍 No plastic detected in this image. Try another photo!")

                        st.session_state.points += points_earned
                        st.session_state.scan_history.append({
                            "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                            "plastic_type": plastic_key,
                            "points": points_earned,
                            "plastic_detected": result["plastic_detected"]
                        })

                    except Exception:
                        st.error(APP_ERROR_MESSAGE)

        # Demo mode
        if demo_plastic and demo_plastic != "-- Select --" and st.button("▶️ Run Demo Scan"):
            pts = PLASTIC_POINTS[demo_plastic]
            if pts > 0:
                st.balloons()
                st.success(f"✅ Demo: **{demo_plastic}** detected! You earned **+{pts} points!** 🏆")
                st.session_state.points += pts
                st.session_state.scan_history.append({
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "plastic_type": demo_plastic,
                    "points": pts,
                    "plastic_detected": True
                })
                st.info("🌱 Eco Tip: Collect this plastic and submit to your local PlasticScan BD collection point to redeem your points!")
            else:
                st.info("🔍 No plastic found! Keep looking — every piece counts!")

# ── TAB 2: REWARDS ────────────────────────────────────────────────────────────
with tab2:
    st.markdown("### 🎁 Reward Store / পুরস্কার স্টোর")
    st.markdown(f"**Your Points: {st.session_state.points} 🏆** | *তোমার পয়েন্ট*")
    st.divider()

    for reward in REWARDS:
        can_redeem = st.session_state.points >= reward["points"]
        col_r1, col_r2, col_r3 = st.columns([3, 1, 1])
        with col_r1:
            st.markdown(f"{'✅' if can_redeem else '🔒'} **{reward['name']}**")
        with col_r2:
            st.markdown(f"*{reward['points']} pts*")
        with col_r3:
            if can_redeem:
                if st.button(f"Redeem", key=f"redeem_{reward['name']}"):
                    st.session_state.points -= reward["points"]
                    st.success(f"🎉 Redeemed: {reward['name']}!")
            else:
                st.markdown(f"*Need {reward['points'] - st.session_state.points} more*")

    st.divider()
    st.markdown("### 💰 Point Values / পয়েন্ট মূল্য তালিকা")
    for plastic, pts in PLASTIC_POINTS.items():
        if pts > 0:
            bar = "🟢" * (pts // 3)
            st.markdown(f"**{plastic}** — {pts} pts  {bar}")

# ── TAB 3: HISTORY ────────────────────────────────────────────────────────────
with tab3:
    st.markdown("### 📜 Scan History / স্ক্যান ইতিহাস")
    if not st.session_state.scan_history:
        st.info("No scans yet! Go to 'Scan Plastic' tab and start scanning! 📷")
    else:
        for scan in reversed(st.session_state.scan_history):
            icon = "✅" if scan["plastic_detected"] else "❌"
            st.markdown(f"""
            **{icon} {scan['time']}** | {scan['plastic_type']} | **+{scan['points']} pts**
            """)

# ── TAB 4: ABOUT ──────────────────────────────────────────────────────────────
with tab4:
    st.markdown("""
    ### 🌿 About PlasticScan BD

    **PlasticScan BD** is an AI-powered community plastic detection and reward system
    designed for rural Bangladesh as part of **Climate Camp 2026**.

    ---
    #### 🔄 How It Works / কীভাবে কাজ করে:
    1. 📷 **Spot** plastic waste in your village / গ্রামে প্লাস্টিক খুঁজো
    2. 📱 **Scan** it using this app / অ্যাপ দিয়ে স্ক্যান করো
    3. 🏆 **Earn** points for each detection / পয়েন্ট পাও
    4. ♻️ **Submit** collected plastic to collection point / সংগ্রহ করে জমা দাও
    5. 🎁 **Redeem** points for rewards / পুরস্কার নাও

    ---
    #### 🤖 Technology / প্রযুক্তি:
    - **Google Gemini AI** — Computer vision for plastic detection
    - **Streamlit** — Web app framework
    - **Python** — Backend logic

    ---
    #### 🌱 Impact / প্রভাব:
    - Reduces plastic pollution in rural areas
    - Creates economic incentive for waste collection
    - Empowers youth & women as environmental leaders
    - Combines community knowledge with AI technology

    ---
    #### 👥 Team / দল:
    *Youth-led team from rural Bangladesh*
    *#GenerationRestoration | Climate Camp 2026*
    """)

    st.info("💡 **For Climate Camp 2026 judges:** This is a working prototype. "
            "The full version will include GPS mapping of collection points, "
            "WhatsApp integration, and offline mode for low-connectivity areas.")
