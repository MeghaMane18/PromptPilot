import streamlit as st
import requests
from streamlit_option_menu import option_menu

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="PromptPilot | AI Prompt Engineer",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = "http://127.0.0.1:8000/api/prompts"


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background: radial-gradient(
        circle at top left,
        #21164a 0%,
        #0b1020 45%,
        #080c18 100%
    );
    color: #f5f3ff;
}

.block-container {
    padding-top: 2rem;
    max-width: 1250px;
}

#MainMenu, footer, header {
    visibility: hidden;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #11172b, #0b1020);
    border-right: 1px solid #302653;
}

.hero {
    padding: 35px;
    border-radius: 22px;
    background: linear-gradient(
        120deg,
        #5521a8,
        #263c91,
        #14204b
    );
    border: 1px solid #8061df;
    margin-bottom: 25px;
    box-shadow: 0 10px 40px rgba(103, 58, 183, 0.2);
}

.hero h1 {
    color: white;
    font-size: 42px;
}

.hero p {
    color: #ddd6fe;
    font-size: 16px;
}

.section-title {
    color: #c4b5fd;
    font-size: 23px;
    font-weight: bold;
}

.stTextArea textarea {
    background-color: #141b30 !important;
    color: white !important;
    border: 1px solid #55458e !important;
    border-radius: 12px !important;
}

.stTextInput input {
    background-color: #141b30 !important;
    color: white !important;
    border: 1px solid #55458e !important;
}

.stSelectbox div[data-baseweb="select"] > div {
    background-color: #141b30;
    color: white;
    border-color: #55458e;
}

.stButton > button {
    background: linear-gradient(90deg, #8b5cf6, #3b82f6);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 12px;
    font-weight: bold;
    transition: 0.3s;
}

.stButton > button:hover {
    box-shadow: 0 0 20px rgba(139, 92, 246, 0.7);
    color: white;
}

.feature-card {
    background: #151d34;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #493b7c;
    min-height: 125px;
}

.feature-card h3 {
    color: #c4b5fd;
    font-size: 18px;
}

.feature-card p {
    color: #a5b4fc;
    font-size: 14px;
}

.result-card {
    background: #151d34;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #493b7c;
    margin-bottom: 15px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    st.markdown(
        "<h1 style='color:#c4b5fd;text-align:center;'>✦ PromptPilot</h1>",
        unsafe_allow_html=True
    )

    st.caption("YOUR AI PROMPT ENGINEERING WORKSPACE")

    selected_page = option_menu(
        menu_title="WORKSPACE",
        options=["Home", "Prompt History", "About"],
        icons=["house-fill", "clock-history", "info-circle-fill"],
        menu_icon="stars",
        default_index=0,
        styles={
            "container": {
                "background-color": "transparent",
                "padding": "5px"
            },
            "icon": {
                "color": "#a78bfa",
                "font-size": "18px"
            },
            "nav-link": {
                "color": "#cbd5e1",
                "font-size": "15px",
                "text-align": "left",
                "margin": "5px",
                "border-radius": "10px"
            },
            "nav-link-selected": {
                "background-color": "#493080",
                "color": "white"
            }
        }
    )

    st.divider()

    st.markdown(
        "<p style='color:#94a3b8;text-align:center;'>"
        "⚡ Powered by Groq AI</p>",
        unsafe_allow_html=True
    )


# ==========================================
# HOME PAGE
# ==========================================

if selected_page == "Home":

    st.markdown("""
    <div class="hero">
        <h1>Ideas into powerful prompts. ✨</h1>
        <p>Your intelligent AI prompt engineering workspace.</p>
        <p>Generate • Evaluate • Refine • Improve</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">Create Your Perfect Prompt</div>',
        unsafe_allow_html=True
    )

    st.write("Describe what you want AI to accomplish.")

    user_description = st.text_area(
        "Requirements",
        placeholder=(
            "Example: Build an AI-powered application using Python..."
        ),
        height=180,
        label_visibility="collapsed"
    )

    col1, col2 = st.columns(2)

    # ======================================
    # AI TOOL SELECTOR
    # ======================================

    with col1:

        st.markdown("### 🎯 Smart AI Tool Selector")

        tool_categories = {
            "AI Chatbots": [
                "ChatGPT", "Claude", "Gemini", "Grok",
                "DeepSeek", "Meta AI", "Microsoft Copilot",
                "Mistral Le Chat", "Qwen", "Poe"
            ],

            "Coding Assistants": [
                "GitHub Copilot", "Cursor", "Windsurf",
                "Replit AI", "Amazon Q Developer",
                "Codeium", "Tabnine", "Bolt", "Lovable"
            ],

            "Image Generation": [
                "Midjourney", "DALL-E", "Leonardo AI",
                "Ideogram", "Adobe Firefly",
                "Stable Diffusion", "FLUX", "Canva AI"
            ],

            "Video Generation": [
                "Runway", "Pika", "Kling AI", "Sora",
                "Synthesia", "HeyGen", "Luma Dream Machine"
            ],

            "Research & Productivity": [
                "Perplexity AI", "NotebookLM", "Elicit",
                "Consensus", "Gamma", "Notion AI"
            ],

            "Other AI Tools": [
                "Other / Custom Tool"
            ]
        }

        selected_category = st.selectbox(
            "Choose AI Tool Category",
            list(tool_categories.keys()),
            key="tool_category"
        )

        selected_tool = st.selectbox(
            "Choose Your AI Tool",
            tool_categories[selected_category],
            key="selected_ai_tool"
        )

        if selected_tool == "Other / Custom Tool":

            target_tool = st.text_input(
                "Enter Your AI Tool Name",
                placeholder="Example: Any new AI tool...",
                key="custom_ai_tool"
            )

        else:
            target_tool = selected_tool

    # ======================================
    # PROMPT MODE
    # ======================================

    with col2:

        st.markdown("### ⚡ Prompt Customization")

        prompt_mode = st.selectbox(
            "Choose Prompt Mode",
            [
                "Smart Optimization",
                "Detailed Prompt",
                "Creative Prompt"
            ]
        )

        st.caption(
            "Smart: Balanced prompts | "
            "Detailed: Comprehensive instructions | "
            "Creative: Innovative and imaginative prompts"
        )

    st.write("")

    # ======================================
    # GENERATE PROMPT
    # ======================================

    if st.button(
        "✨ Generate My Optimized Prompt",
        use_container_width=True
    ):

        if not user_description.strip():

            st.warning("Please enter your requirements first.")

        elif not target_tool.strip():

            st.warning("Please enter your AI tool name.")

        else:

            st.session_state.pop("prompt_result", None)

            payload = {
                "user_description": user_description,
                "target_tool": target_tool,
                "prompt_mode": prompt_mode
            }

            try:

                with st.spinner(
                    "🤖 PromptPilot is analyzing, evaluating "
                    "and optimizing your prompt..."
                ):

                    response = requests.post(
                        f"{API_URL}/generate",
                        json=payload,
                        timeout=180
                    )

                if response.status_code == 200:

                    result = response.json()

                    if result["status"] == "needs_clarification":

                        st.warning(
                            "We need a little more information "
                            "to create your prompt."
                        )

                        for question in result["questions"]:
                            st.write("•", question)

                    elif result["status"] == "success":

                        st.session_state["prompt_result"] = result

                        st.success(
                            "Your optimized prompt is ready!"
                        )

                    else:

                        st.error("Unexpected response from backend.")

                else:

                    st.error(
                        f"Backend error: {response.text}"
                    )

            except requests.exceptions.ConnectionError:

                st.error(
                    "Cannot connect to PromptPilot backend. "
                    "Please start FastAPI first."
                )

            except requests.exceptions.Timeout:

                st.error(
                    "The AI request took too long. Please try again."
                )

            except requests.exceptions.RequestException as error:

                st.error(f"Request failed: {error}")

    # ======================================
    # DISPLAY FINAL OPTIMIZED PROMPT
    # ======================================

    if "prompt_result" in st.session_state:

        result = st.session_state["prompt_result"]

        st.divider()

        st.markdown("## 🎉 Your Optimized Prompt")

        st.markdown(
            "Your prompt has been generated, evaluated and refined "
            "automatically. It is ready to use!"
        )

        # Prompt information

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Prompt ID",
                result["prompt_id"]
            )

        with col2:
            st.metric(
                "Task Category",
                result["category"].replace("_", " ").title()
            )

        with col3:
            st.metric(
                "Target AI Tool",
                result["target_tool"]
            )

        # Main final prompt

        st.markdown("### 🚀 Ready-to-Use Prompt")

        st.code(
            result["refined_prompt"],
            language="text"
        )

        st.caption(
            "Copy this optimized prompt and paste it into your selected AI tool."
        )

        # Quality score

        evaluation = result.get("evaluation", {})

        st.divider()

        score_col, info_col = st.columns([1, 2])

        with score_col:

            overall_score = evaluation.get("overall_score", 0)

            st.metric(
                "Prompt Quality Score",
                f"{overall_score}/100"
            )

            st.progress(overall_score / 100)

        with info_col:

            st.markdown("### ✨ Optimized for You")

            st.write(
                f"**Selected Mode:** {result.get('prompt_mode', prompt_mode)}"
            )

            st.write(
                f"**AI Tool:** {result['target_tool']}"
            )

            st.write(
                "Your prompt was automatically evaluated and improved."
            )

        # Optional AI analysis

        with st.expander("🔍 View AI Analysis & Improvements"):

            st.markdown("### 📊 Prompt Evaluation")

            scores = evaluation.get("scores", {})

            for criterion, score in scores.items():

                st.write(
                    f"**{criterion.replace('_', ' ').title()}**"
                )

                st.progress(score / 20)

                st.caption(f"{score}/20")

            st.divider()

            st.markdown("### ✅ Strengths")

            for item in evaluation.get("strengths", []):
                st.write(f"• {item}")

            st.markdown("### ⚠️ Areas to Improve")

            for item in evaluation.get("weaknesses", []):
                st.write(f"• {item}")

            st.divider()

            st.markdown("### ✨ Improvements Made")

            for item in result.get("improvements", []):
                st.write(f"• {item}")

            st.divider()

            st.markdown("### 📝 Original Generated Prompt")

            st.caption(
                "This is the initial version before AI refinement."
            )

            st.code(
                result["generated_prompt"],
                language="text"
            )

        # ==================================
        # FEEDBACK
        # ==================================

        st.divider()

        st.markdown("### 💬 Rate Your Experience")

        rating = st.select_slider(
            "How useful was this optimized prompt?",
            options=[1, 2, 3, 4, 5],
            value=5
        )

        feedback_text = st.text_area(
            "Share your feedback (optional)",
            placeholder="Tell us what you liked or what could improve..."
        )

        if st.button("Submit Feedback"):

            try:

                feedback_response = requests.post(
                    f"{API_URL}/feedback",
                    json={
                        "prompt_id": result["prompt_id"],
                        "rating": rating,
                        "feedback": feedback_text
                    },
                    timeout=30
                )

                if feedback_response.status_code == 200:

                    st.success(
                        "Thank you! Your feedback was saved."
                    )

                else:

                    st.error(
                        f"Could not save feedback: "
                        f"{feedback_response.text}"
                    )

            except requests.exceptions.RequestException as error:

                st.error(f"Feedback request failed: {error}")

    # ======================================
    # FEATURE CARDS
    # ======================================

    st.write("")
    st.divider()

    st.markdown("### Why PromptPilot?")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown("""
        <div class="feature-card">
            <h3>🧠 Smart AI</h3>
            <p>Automatically understands your task and its domain.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown("""
        <div class="feature-card">
            <h3>📊 Intelligent Evaluation</h3>
            <p>Measures prompt quality using five evaluation criteria.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:

        st.markdown("""
        <div class="feature-card">
            <h3>🚀 Automatic Optimization</h3>
            <p>Transforms rough ideas into refined, ready-to-use prompts.</p>
        </div>
        """, unsafe_allow_html=True)


# ==========================================
# PROMPT HISTORY PAGE
# ==========================================

elif selected_page == "Prompt History":

    st.markdown("## 🕘 Prompt History")

    st.write(
        "Explore your previously generated and optimized prompts."
    )

    try:

        with st.spinner("Loading your prompt history..."):

            response = requests.get(
                f"{API_URL}/history",
                timeout=30
            )

        if response.status_code == 200:

            history_data = response.json()

            # ==================================
            # DELETE ALL HISTORY
            # ==================================

            if history_data["history"]:

                st.markdown("### 🧹 Manage Prompt History")

                if st.button(
                    "🗑️ Delete All History",
                    key="delete_all_history",
                    type="secondary"
                ):
                    st.session_state["confirm_delete_all_history"] = True

                if st.session_state.get("confirm_delete_all_history", False):

                    st.warning(
                        "Are you sure you want to delete ALL saved prompts? "
                        "This will also delete their associated feedback. "
                        "This action cannot be undone."
                    )

                    delete_all_col, cancel_all_col = st.columns(2)

                    with delete_all_col:

                        if st.button(
                            "Yes, Delete All",
                            key="confirm_delete_all_history_yes",
                            type="primary"
                        ):

                            try:

                                delete_all_response = requests.delete(
                                    f"{API_URL}/history/all",
                                    timeout=30
                                )

                                if delete_all_response.status_code == 200:

                                    result = delete_all_response.json()

                                    deleted_count = result.get(
                                        "deleted_count", 0
                                    )

                                    st.session_state.pop(
                                        "confirm_delete_all_history",
                                        None
                                    )

                                    # Clear pending individual-delete confirmations.
                                    for key in list(st.session_state.keys()):

                                        if key.startswith("confirm_delete_"):
                                            st.session_state.pop(key, None)

                                    st.success(
                                        f"Successfully deleted {deleted_count} "
                                        f"prompt(s) from history."
                                    )

                                    st.rerun()

                                else:

                                    st.error(
                                        "Could not delete prompt history: "
                                        f"{delete_all_response.text}"
                                    )

                            except requests.exceptions.RequestException as error:

                                st.error(
                                    f"Delete request failed: {error}"
                                )

                    with cancel_all_col:

                        if st.button(
                            "Cancel",
                            key="confirm_delete_all_history_cancel"
                        ):

                            st.session_state.pop(
                                "confirm_delete_all_history",
                                None
                            )

                            st.rerun()

                st.divider()

            # ==================================
            # TOTAL SAVED PROMPTS
            # ==================================

            st.metric(
                "Total Saved Prompts",
                history_data["total"]
            )

            # ==================================
            # DISPLAY PROMPT HISTORY
            # ==================================

            if history_data["history"]:

                for item in history_data["history"]:

                    with st.expander(
                        f"Prompt #{item['id']} | "
                        f"{item['category'].replace('_', ' ').title()} | "
                        f"Score: {item['evaluation_score']}/100"
                    ):

                        st.write("**Original Requirements**")

                        st.write(item["original_prompt"])

                        st.divider()

                        st.markdown("**🚀 Optimized Prompt**")

                        if item.get("refined_prompt"):

                            st.code(
                                item["refined_prompt"],
                                language="text"
                            )

                        else:

                            st.info("No refined prompt available.")

                        with st.expander(
                            "View Original Generated Prompt"
                        ):

                            st.code(
                                item["generated_prompt"],
                                language="text"
                            )

                        st.caption(
                            f"Target Tool: {item['target_tool']} | "
                            f"Created: {item['created_at']}"
                        )

                        st.divider()

                        # ==================================
                        # DELETE INDIVIDUAL PROMPT
                        # ==================================

                        if st.button(
                            "🗑️ Delete This Prompt",
                            key=f"delete_prompt_{item['id']}",
                            type="secondary"
                        ):

                            st.session_state[
                                f"confirm_delete_{item['id']}"
                            ] = True

                        # ==================================
                        # INDIVIDUAL DELETE CONFIRMATION
                        # ==================================

                        if st.session_state.get(
                            f"confirm_delete_{item['id']}",
                            False
                        ):

                            st.warning(
                                "Are you sure you want to delete "
                                "this prompt? This action cannot be undone."
                            )

                            confirm_col, cancel_col = st.columns(2)

                            with confirm_col:

                                if st.button(
                                    "Yes, Delete",
                                    key=f"confirm_yes_{item['id']}",
                                    type="primary"
                                ):

                                    try:

                                        delete_response = requests.delete(
                                            f"{API_URL}/{item['id']}",
                                            timeout=30
                                        )

                                        if delete_response.status_code == 200:

                                            st.session_state.pop(
                                                f"confirm_delete_{item['id']}",
                                                None
                                            )

                                            st.success(
                                                "Prompt deleted successfully!"
                                            )

                                            st.rerun()

                                        elif delete_response.status_code == 404:

                                            st.error(
                                                "Prompt was not found. "
                                                "Refresh the history."
                                            )

                                        else:

                                            st.error(
                                                f"Deletion failed: "
                                                f"{delete_response.text}"
                                            )

                                    except requests.exceptions.RequestException as error:

                                        st.error(
                                            f"Delete request failed: {error}"
                                        )

                            with cancel_col:

                                if st.button(
                                    "Cancel",
                                    key=f"confirm_cancel_{item['id']}"
                                ):

                                    st.session_state.pop(
                                        f"confirm_delete_{item['id']}",
                                        None
                                    )

                                    st.rerun()

            else:

                st.info("No prompts have been saved yet.")

        else:

            st.error("Unable to retrieve prompt history.")

    except requests.exceptions.ConnectionError:

        st.error("Please start the FastAPI backend.")

    except requests.exceptions.RequestException as error:

        st.error(f"History request failed: {error}")


# ==========================================
# ABOUT PAGE
# ==========================================

elif selected_page == "About":

    st.markdown("## ✨ About PromptPilot")

    st.markdown("""
    <div class="hero">
        <h1>Meet PromptPilot 🚀</h1>
        <p>
        An intelligent Hybrid AI Prompt Engineer that transforms
        simple ideas into clear, structured and optimized prompts.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 🧠 Core Capabilities")

    capabilities = [
        "Intelligent task classification",
        "Requirement analysis and clarification",
        "Specialized prompt generation",
        "AI-powered prompt evaluation",
        "Automatic prompt refinement",
        "Prompt history and user feedback"
    ]

    for capability in capabilities:
        st.write(f"✦ {capability}")

    st.divider()

    st.markdown("### 🛠️ Technology Stack")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("""
        **Backend**
        - Python
        - FastAPI
        - Groq API
        - SQLite
        """)

    with col2:

        st.markdown("""
        **Frontend**
        - Streamlit
        - Custom CSS
        - Requests
        - Streamlit Option Menu
        """)

    st.success(
        "Built as an AI Engineering portfolio project."
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    "<center style='color:#9298b5;'>"
    "🚀 PromptPilot | Powered by Groq AI | "
    "Built with Python, FastAPI and Streamlit"
    "</center>",
    unsafe_allow_html=True
)