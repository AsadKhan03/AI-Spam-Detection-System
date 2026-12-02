
import streamlit as st
import requests
from datetime import datetime
import pandas as pd

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="AI Spam Detection Dashboard",
    page_icon="🛡️",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000/predict"

# ---------------- SESSION STATE ----------------

if "history" not in st.session_state:
    st.session_state.history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background-color: #101827;
    color: #f1f5f9;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1250px;
}

.hero {
    background: linear-gradient(135deg, #172554, #312e81);
    padding: 30px;
    border-radius: 18px;
    margin-bottom: 25px;
    border: 1px solid #3730a3;
}

.hero h1 {
    color: white;
    font-size: 32px;
    margin-bottom: 8px;
}

.hero p {
    color: #c7d2fe;
    font-size: 16px;
}

.section-title {
    font-size: 22px;
    font-weight: 700;
    margin-top: 15px;
    margin-bottom: 15px;
    color: #e2e8f0;
}

div[data-testid="stMetric"] {
    background: #1e293b;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #334155;
}

div[data-testid="stMetricValue"] {
    color: #38bdf8;
}

.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 45px;
}

.stTextArea textarea {
    background-color: #1e293b;
    color: white;
    border-radius: 10px;
}

.stSelectbox div[data-baseweb="select"] {
    border-radius: 10px;
}

.footer {
    text-align: center;
    color: #94a3b8;
    padding: 20px;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)

# ---------------- DASHBOARD HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>🛡️ AI Smart Spam Detection System</h1>
    <p>
        Intelligent SMS and Email analysis powered by
        Machine Learning, Python and FastAPI.
    </p>
</div>
""", unsafe_allow_html=True)

# ---------------- DASHBOARD STATISTICS ----------------

history = st.session_state.history

total = len(history)
spam_count = sum(
    1 for item in history
    if item["Prediction"] == "Spam"
)
safe_count = total - spam_count

st.markdown(
    '<div class="section-title">📊 Dashboard Overview</div>',
    unsafe_allow_html=True
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Messages Analyzed", total)

with col2:
    st.metric("Spam Messages", spam_count)

with col3:
    st.metric("Safe Messages", safe_count)

st.divider()

# ---------------- MESSAGE ANALYZER ----------------

st.markdown(
    '<div class="section-title">📩 Message Analyzer</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    with st.form("message_form"):

        message_type = st.selectbox(
            "Select Message Type",
            ["SMS", "Email"]
        )

        if message_type == "Email":

            subject = st.text_input(
                "Email Subject",
                placeholder="Enter email subject..."
            )

            message_body = st.text_area(
                "Email Body",
                height=160,
                placeholder="Enter email content..."
            )

            message = subject + "\n" + message_body

        else:

            message = st.text_area(
                "Enter your SMS message",
                height=160,
                placeholder="Type your message here..."
            )

        analyze = st.form_submit_button(
            "🔍 Analyze Message",
            type="primary",
            use_container_width=True
        )

    if analyze:

        if not message.strip():

            st.warning("Please enter a message first.")

        else:

            try:

                with st.spinner("AI is analyzing your message..."):

                    response = requests.post(
                        API_URL,
                        json={"message": message},
                        timeout=30
                    )

                    response.raise_for_status()

                    result = response.json()

                prediction = result["prediction"]
                confidence = float(result["confidence"])

                st.session_state.last_result = {
                    "Message": message,
                    "Prediction": prediction,
                    "Confidence": confidence
                }

                st.session_state.history.append({
                    "Time": datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),
                    "Type": message_type,
                    "Message": message,
                    "Prediction": prediction,
                    "Confidence": confidence
                })

            except requests.exceptions.RequestException as e:

                st.session_state.last_result = None
                st.error(f"API connection error: {e}")

            except (KeyError, ValueError, TypeError) as e:

                st.session_state.last_result = None
                st.error(f"Invalid API response: {e}")

# ---------------- PREDICTION RESULT ----------------

if st.session_state.last_result:

    result = st.session_state.last_result

    st.markdown(
        '<div class="section-title">🎯 Analysis Result</div>',
        unsafe_allow_html=True
    )

    with st.container(border=True):

        if result["Prediction"] == "Spam":

            st.error(
                "🚨 SPAM MESSAGE DETECTED"
            )

        else:

            st.success(
                "✅ MESSAGE IS NOT SPAM"
            )

        st.metric(
            "Prediction Confidence",
            f'{result["Confidence"]:.2f}%'
        )

        st.progress(
            max(0.0, min(result["Confidence"] / 100, 1.0))
        )

        with st.expander("View Analyzed Message"):
            st.write(result["Message"])

# ---------------- DETECTION HISTORY ----------------

st.divider()

st.markdown(
    '<div class="section-title">📚 Detection History</div>',
    unsafe_allow_html=True
)

if st.session_state.history:

    history_df = pd.DataFrame(
        st.session_state.history
    )

    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True
    )

    # Export detection history
    csv_data = history_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="📥 Download Detection History (CSV)",
        data=csv_data,
        file_name="spam_detection_history.csv",
        mime="text/csv",
        use_container_width=True
    )


    if st.button("🗑️ Clear Detection History"):

        st.session_state.history = []
        st.session_state.last_result = None
        st.rerun()

else:

    st.info(
        "No messages analyzed yet. "
        "Start analyzing messages to see your history."
    )

# ---------------- FOOTER ----------------

st.divider()

st.markdown("""
<div class="footer">
    🛡️ AI Smart Spam Detection System<br>
    Powered by Python | Machine Learning | FastAPI | Streamlit
</div>
""", unsafe_allow_html=True)
