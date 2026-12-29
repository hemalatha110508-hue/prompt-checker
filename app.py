
import streamlit as st
import sqlite3
import hashlib
import secrets
import os
import re
from datetime import datetime
from dotenv import load_dotenv
from google import genai

# =====================================
# CONFIGURATION
# =====================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
DB_NAME = "prompt_checker_v2.db"

st.set_page_config(
    page_title="Prompt Checker",
    page_icon="PC",
    layout="wide"
)

# =====================================
# DATABASE
# =====================================

def connect_db():
    return sqlite3.connect(DB_NAME)

def setup_database():
    conn = connect_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            prompt TEXT NOT NULL,
            score INTEGER,
            feedback TEXT,
            improved TEXT,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()

setup_database()

# =====================================
# PASSWORD SECURITY
# =====================================

def hash_password(password):
    salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()

    return salt + ":" + hashed

def verify_password(password, saved_password):
    try:
        salt, old_hash = saved_password.split(":")

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt.encode(),
            100000
        ).hex()

        return secrets.compare_digest(new_hash, old_hash)

    except Exception:
        return False

# =====================================
# GEMINI AI - FAST ANALYSIS
# =====================================

@st.cache_resource
def get_gemini_client():
    if not API_KEY:
        return None

    return genai.Client(api_key=API_KEY)

def analyse_prompt(prompt):

    if not API_KEY:
        return None, "API key not found. Check your .env file."

    try:
        client = get_gemini_client()

        instruction = f"""
You are a prompt quality evaluator.

Analyse this prompt and respond briefly.

Start with exactly:
Score: NN/100

Include:
1. Overall assessment (one sentence)
2. Strengths (two points)
3. Weaknesses (two points)
4. One improvement suggestion
5. Improved prompt

Use simple English.
Keep the complete answer under 150 words.

PROMPT:
{prompt}
"""

        response = client.models.generate_content(
            model=MODEL,
            contents=instruction,
            config={
                "temperature": 0.2,
                "max_output_tokens": 250
            }
        )

        answer = response.text

        if not answer:
            return None, "Gemini returned an empty response. Try again."

        match = re.search(
            r"Score\s*:\s*(\d{1,3})\s*/\s*100",
            answer,
            re.IGNORECASE
        )

        if not match:
            return None, "Gemini did not return a valid score. Try again."

        score = max(0, min(100, int(match.group(1))))

        return {
            "score": score,
            "feedback": answer
        }, None

    except Exception as e:

        error_text = str(e).upper()

        if "503" in error_text or "UNAVAILABLE" in error_text:
            return None, "Gemini is busy. Please try again shortly."

        if "429" in error_text or "RESOURCE_EXHAUSTED" in error_text:
            return None, "API limit reached. Please check your quota."

        if "404" in error_text or "NOT_FOUND" in error_text:
            return None, "Model unavailable. Check GEMINI_MODEL in .env."

        if "401" in error_text or "403" in error_text:
            return None, "API key authentication failed. Check your key."

        return None, "Gemini API error: " + str(e)

# =====================================
# HISTORY
# =====================================

def save_history(user_id, prompt, score, feedback):

    conn = connect_db()

    conn.execute("""
        INSERT INTO history
        (user_id, prompt, score, feedback, improved, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        prompt,
        score,
        feedback,
        "",
        datetime.now().strftime("%d-%m-%Y %H:%M")
    ))

    conn.commit()
    conn.close()

def get_history(user_id):

    conn = connect_db()

    rows = conn.execute("""
        SELECT id, prompt, score, feedback, created_at
        FROM history
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,)).fetchall()

    conn.close()
    return rows

# =====================================
# SESSION STATE
# =====================================

if "user" not in st.session_state:
    st.session_state.user = None

if "page" not in st.session_state:
    st.session_state.page = "Home"

if "analysis" not in st.session_state:
    st.session_state.analysis = None

def navigate(page):
    st.session_state.page = page

# =====================================
# CSS DESIGN
# =====================================

st.markdown("""
<style>

.stApp {
    background-color: #f5f7fa !important;
}

.block-container {
    max-width: 1150px;
    padding-top: 2rem;
}

h1, h2, h3, h4 {
    color: #172b4d !important;
    opacity: 1 !important;
    font-weight: 700 !important;
    -webkit-text-fill-color: #172b4d !important;
}
p, label, li {
    color: #344054 !important;
    opacity: 1 !important;
}

section[data-testid="stSidebar"] {
    background-color: #edf2f8 !important;
}

/* Buttons */
div[data-testid="stButton"] button,
div[data-testid="stFormSubmitButton"] button {
    background-color: #193b67 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border: 1px solid #193b67 !important;
    border-radius: 8px !important;
    min-height: 45px !important;
    opacity: 1 !important;
}

div[data-testid="stButton"] button *,
div[data-testid="stButton"] button p,
div[data-testid="stButton"] button span,
div[data-testid="stButton"] button div,
div[data-testid="stFormSubmitButton"] button * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 1 !important;
}

div[data-testid="stButton"] button:hover,
div[data-testid="stFormSubmitButton"] button:hover {
    background-color: #315c8b !important;
    border-color: #315c8b !important;
}

/* Inputs */
div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea {
    background-color: #ffffff !important;
    color: #172b4d !important;
    border: 1px solid #cbd5e1 !important;
}

div[data-testid="stTextInput"] input::placeholder,
div[data-testid="stTextArea"] textarea::placeholder {
    color: #667085 !important;
    -webkit-text-fill-color: #667085 !important;
}

/* Cards */
div[data-testid="stMetric"] {
    background-color: #ffffff !important;
    border: 1px solid #e2e7ee;
    padding: 18px;
    border-radius: 8px;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #172b4d !important;
}

div[data-testid="stExpander"] {
    background-color: #ffffff;
    border-radius: 8px;
}

</style>
""", unsafe_allow_html=True)

# =====================================
# SIDEBAR NAVIGATION
# =====================================

with st.sidebar:

    st.title("Prompt Checker")
    st.caption("Your prompt analysis workspace")
    st.divider()

    if st.session_state.user:

        user = st.session_state.user
        st.write("Welcome, " + user["first_name"])

        pages = [
            "Dashboard",
            "Check Prompt",
            "Check Multiple Prompts",
            "Compare Prompts",
            "Analysis Results",
            "Prompt History",
            "Your Profile",
            "Settings",
            "Contact Us"
        ]

        for item in pages:

            if st.button(
                item,
                key="nav_" + item,
                use_container_width=True
            ):
                navigate(item)
                st.rerun()

        st.divider()

        if st.button("Logout", use_container_width=True):
            st.session_state.user = None
            st.session_state.analysis = None
            navigate("Home")
            st.rerun()

    else:

        for item in ["Home", "Login", "Sign Up", "Contact Us"]:

            if st.button(
                item,
                key="guest_" + item,
                use_container_width=True
            ):
                navigate(item)
                st.rerun()

page = st.session_state.page

# =====================================
# HOME
# =====================================

if page == "Home":

    st.title("Prompt Checker")
    st.subheader("Write better prompts. Get better results.")

    st.write("""
    Prompt Checker helps you evaluate prompts,
    identify missing information and improve prompt quality
    using AI-powered analysis.
    """)

    st.divider()
    st.markdown("### What we offer")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("#### Prompt Analysis")
        st.write("Understand the quality and clarity of your prompts.")

    with c2:
        st.markdown("#### Prompt Comparison")
        st.write("Compare two prompts and find the stronger one.")

    with c3:
        st.markdown("#### Analysis History")
        st.write("View your previous prompt analysis.")

    st.divider()

    a, b = st.columns(2)

    with a:
        if st.button("Create Account", use_container_width=True):
            navigate("Sign Up")
            st.rerun()

    with b:
        if st.button("Login", use_container_width=True):
            navigate("Login")
            st.rerun()

# =====================================
# SIGN UP
# =====================================

elif page == "Sign Up":

    st.title("Create Account")

    with st.form("signup_form"):

        first = st.text_input("First Name")
        last = st.text_input("Last Name")
        username = st.text_input("Username")
        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")
        confirm = st.text_input("Confirm Password", type="password")

        submit = st.form_submit_button("Sign Up")

    if submit:

        if not all([
            first.strip(),
            last.strip(),
            username.strip(),
            email.strip(),
            password,
            confirm
        ]):
            st.error("Please fill in all fields.")

        elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()):
            st.error("Enter a valid email address.")

        elif len(password) < 6:
            st.error("Password must contain at least 6 characters.")

        elif password != confirm:
            st.error("Passwords do not match.")

        else:

            conn = connect_db()

            try:

                conn.execute("""
                    INSERT INTO users
                    (first_name, last_name, username, email, password, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    first.strip(),
                    last.strip(),
                    username.strip(),
                    email.strip().lower(),
                    hash_password(password),
                    datetime.now().strftime("%d-%m-%Y")
                ))

                conn.commit()
                st.success("Account created successfully. Please login.")

            except sqlite3.IntegrityError:
                st.error("Username or email already exists.")

            finally:
                conn.close()

# =====================================
# LOGIN
# =====================================

elif page == "Login":

    st.title("Login")

    with st.form("login_form"):

        username = st.text_input("Username or Email")
        password = st.text_input("Password", type="password")

        submit = st.form_submit_button("Login")

    if submit:

        conn = connect_db()

        row = conn.execute("""
            SELECT id, first_name, last_name, username, email, password
            FROM users
            WHERE username = ? OR email = ?
        """, (
            username.strip(),
            username.strip().lower()
        )).fetchone()

        conn.close()

        if row and verify_password(password, row[5]):

            st.session_state.user = {
                "id": row[0],
                "first_name": row[1],
                "last_name": row[2],
                "username": row[3],
                "email": row[4]
            }

            navigate("Dashboard")
            st.rerun()

        else:
            st.error("Incorrect username/email or password.")

# =====================================
# LOGIN PROTECTION
# =====================================

elif not st.session_state.user:

    st.warning("Please login to continue.")

    if st.button("Go to Login"):
        navigate("Login")
        st.rerun()

# =====================================
# DASHBOARD
# =====================================

elif page == "Dashboard":

    user = st.session_state.user

    st.title("Dashboard")
    st.write("Welcome back, " + user["first_name"] + ".")

    rows = get_history(user["id"])
    total = len(rows)

    average = (
        round(sum(row[2] or 0 for row in rows) / total, 1)
        if total else 0
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Analyses", total)
    c2.metric("Average Score", str(average) + "/100")
    c3.metric("Account Status", "Active")

    st.divider()
    st.markdown("### Start analysing")

    a, b = st.columns(2)

    with a:
        if st.button("Check a Prompt", use_container_width=True):
            navigate("Check Prompt")
            st.rerun()

    with b:
        if st.button("Compare Prompts", use_container_width=True):
            navigate("Compare Prompts")
            st.rerun()

    st.markdown("### Recent Activity")

    if rows:

        for row in rows[:5]:

            with st.expander("Prompt - " + str(row[4])):
                st.write(row[1])
                st.write("Score:", row[2], "/100")

    else:
        st.info("No analysis available yet.")

# =====================================
# CHECK PROMPT
# =====================================

elif page == "Check Prompt":

    st.title("Check Your Prompt")
    st.write("Enter your prompt below for AI analysis.")

    prompt = st.text_area(
        "Enter Prompt",
        height=190,
        placeholder="Example: Explain Python programming to a beginner..."
    )

    if st.button("Analyse Prompt"):

        if len(prompt.strip()) < 5:
            st.warning("Please enter a valid prompt.")

        else:

            with st.spinner("Analysing your prompt..."):

                result, error = analyse_prompt(prompt.strip())

            if error:
                st.error(error)

            else:

                st.session_state.analysis = {
                    "prompt": prompt.strip(),
                    "score": result["score"],
                    "feedback": result["feedback"]
                }

                save_history(
                    st.session_state.user["id"],
                    prompt.strip(),
                    result["score"],
                    result["feedback"]
                )

                navigate("Analysis Results")
                st.rerun()

# =====================================
# MULTIPLE PROMPTS
# =====================================

elif page == "Check Multiple Prompts":

    st.title("Check Multiple Prompts")
    st.write("Enter up to three prompts to analyse separately.")

    prompts = []

    for i in range(1, 4):

        value = st.text_area(
            "Prompt " + str(i),
            height=100,
            key="multiple_prompt_" + str(i)
        )

        prompts.append(value)

    if st.button("Analyse All"):

        valid_prompts = [
            p.strip() for p in prompts if p.strip()
        ]

        if not valid_prompts:
            st.warning("Enter at least one prompt.")

        else:

            for i, prompt in enumerate(valid_prompts, 1):

                st.divider()
                st.subheader("Prompt " + str(i))

                with st.spinner("Analysing..."):

                    result, error = analyse_prompt(prompt)

                if error:
                    st.error(error)

                else:

                    st.metric(
                        "Prompt Score",
                        str(result["score"]) + "/100"
                    )

                    st.markdown(result["feedback"])

                    save_history(
                        st.session_state.user["id"],
                        prompt,
                        result["score"],
                        result["feedback"]
                    )

# =====================================
# COMPARE PROMPTS
# =====================================

elif page == "Compare Prompts":

    st.title("Compare Prompts")

    col1, col2 = st.columns(2)

    with col1:
        prompt_a = st.text_area("Prompt A", height=180)

    with col2:
        prompt_b = st.text_area("Prompt B", height=180)

    if st.button("Compare Now"):

        if not prompt_a.strip() or not prompt_b.strip():
            st.warning("Please enter both prompts.")

        elif not API_KEY:
            st.error("API key not found. Check your Secrets.")

        else:
            comparison = f"""
Compare these two prompts. Do not answer them.

PROMPT A:
{prompt_a}

PROMPT B:
{prompt_b}

First line must be: **Best Prompt: A** or **Best Prompt: B**
You must choose one.
Then give the reason and one improvement in simple English.
Keep it under 100 words.
"""

            try:
                with st.spinner("Comparing prompts..."):
                    response = get_gemini_client().models.generate_content(
                        model=MODEL,
                        contents=comparison
                    )
                st.markdown("### Comparison Result")
                st.markdown(response.text)

            except Exception as e:
                st.error("Comparison failed: " + str(e))

# =====================================
# ANALYSIS RESULTS
# =====================================

elif page == "Analysis Results":

    st.title("Analysis Results")

    result = st.session_state.analysis

    if result:

        st.markdown("### Your Prompt")
        st.write(result["prompt"])

        st.metric(
            "Prompt Score",
            str(result["score"]) + "/100"
        )

        st.progress(result["score"] / 100)

        st.divider()
        st.markdown("### AI Feedback")
        st.markdown(result["feedback"])

    else:
        st.info("No analysis found. Please check a prompt first.")

# =====================================
# PROMPT HISTORY
# =====================================

elif page == "Prompt History":

    st.title("Prompt History")

    rows = get_history(st.session_state.user["id"])

    if rows:

        for i, row in enumerate(rows, 1):

            with st.expander(
                "Analysis " + str(i) + " - " + str(row[4])
            ):

                st.markdown("**Prompt**")
                st.write(row[1])

                st.markdown("**Score**")
                st.write(str(row[2]) + "/100")

                st.markdown("**Feedback**")
                st.write(row[3])

    else:
        st.info("Your prompt history is empty.")

# =====================================
# PROFILE
# =====================================

elif page == "Your Profile":

    st.title("Your Profile")

    user = st.session_state.user

    st.write("**First Name:**", user["first_name"])
    st.write("**Last Name:**", user["last_name"])
    st.write("**Username:**", user["username"])
    st.write("**Email:**", user["email"])

# =====================================
# SETTINGS
# =====================================

elif page == "Settings":

    st.title("Settings")
    st.subheader("Change Password")

    with st.form("change_password_form"):

        old_password = st.text_input(
            "Current Password",
            type="password"
        )

        new_password = st.text_input(
            "New Password",
            type="password"
        )

        confirm_password = st.text_input(
            "Confirm New Password",
            type="password"
        )

        submit = st.form_submit_button("Update Password")

    if submit:

        user_id = st.session_state.user["id"]
        conn = connect_db()

        row = conn.execute(
            "SELECT password FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if not row or not verify_password(old_password, row[0]):

            st.error("Current password is incorrect.")

        elif len(new_password) < 6:

            st.error("New password must have at least 6 characters.")

        elif new_password != confirm_password:

            st.error("New passwords do not match.")

        else:

            conn.execute(
                "UPDATE users SET password = ? WHERE id = ?",
                (hash_password(new_password), user_id)
            )

            conn.commit()
            st.success("Password updated successfully.")

        conn.close()

# =====================================
# CONTACT US
# =====================================

elif page == "Contact Us":

    st.title("Contact Us")
    st.write("Send us your feedback or questions.")

    with st.form("contact_form"):

        name = st.text_input("Your Name")
        email = st.text_input("Your Email")
        message = st.text_area("Your Message", height=150)

        submit = st.form_submit_button("Submit")

    if submit:

        if not name.strip() or not email.strip() or not message.strip():

            st.error("Please fill in all fields.")

        elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()):

            st.error("Enter a valid email address.")

        else:

            st.success("Thank you for your feedback!")

            st.info(
                "This is a demonstration contact form. "
                "It does not send an email or store the message."
            )
