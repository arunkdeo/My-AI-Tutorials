import streamlit as st
from main import fetch_answer

st.set_page_config(page_title="YouTube Video Analyzer", layout="wide")

# Custom CSS for styling buttons
st.markdown(
    """
    <style>
    /* 1. Submit Button - Blue Theme with Hover Effect */
    div[data-testid="stColumn"]:has(button:contains("Submit")) button:enabled {
        background-color: #0066CC !important;
        color: white !important;
        border-color: #0066CC !important;
        transition: background-color 0.3s ease;
    }
    div[data-testid="stColumn"]:has(button:contains("Submit")) button:enabled:hover {
        background-color: #004C99 !important;
        border-color: #004C99 !important;
    }

    /* 2. Clear Button - Red Theme with Hover Effect */
    div[data-testid="stColumn"]:has(button:contains("Clear")) button {
        background-color: #DC3545 !important;
        color: white !important;
        border-color: #DC3545 !important;
        transition: background-color 0.3s ease;
    }
    div[data-testid="stColumn"]:has(button:contains("Clear")) button:hover {
        background-color: #BD2130 !important;
        border-color: #BD2130 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# 🛠️ PLACE YOUR CUSTOM PYTHON FUNCTIONS HERE
# ==========================================
def fetch_and_process_video(video_id: str, query: str) -> str:
    """
    Example function to fetch data and run your processing pipeline.
    Replace this logic with your API calls, LLM chain, or video analyzer script.
    """
    try:
        response = fetch_answer(video_id, query)
        
        # Output result to be displayed in the text area
        output = f"Analysis completed for Video ID [{video_id}] with Query: {query}\n\nResult:\n\n{response}"
        return output
    except Exception as e:
        return f"Error processing video: {str(e)}"


# Initialize session state variables
if "video_id" not in st.session_state:
    st.session_state.video_id = ""
if "query_text" not in st.session_state:
    st.session_state.query_text = ""
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = ""

def clear_all():
    st.session_state.video_id = ""
    st.session_state.query_text = ""
    st.session_state.analysis_result = ""

# 1. Page Header
st.title("YouTube Video Analyzer")

# 2. Input Fields and Submit Button
col_id, col_query, col_submit = st.columns([3, 4, 1.5], vertical_alignment="bottom")

with col_id:
    video_id_val = st.text_input(
        "YouTube Video ID",
        key="video_id",
        placeholder="Enter YouTube Id like : O61gbmYZJmE",
        label_visibility="collapsed"
    )

with col_query:
    query_text_val = st.text_input(
        "Query Text",
        key="query_text",
        placeholder="Enter your query for video",
        label_visibility="collapsed"
    )

# Input validation
is_id_valid = 10 <= len(video_id_val.strip()) <= 15
is_query_filled = len(query_text_val.strip()) > 0
is_form_valid = is_id_valid and is_query_filled

with col_submit:
    submit_pressed = st.button("Submit", disabled=not is_form_valid, use_container_width=True)

# ==========================================
# ⚙️ TRIGGER FUNCTION & UPDATE TEXT AREA
# ==========================================
if submit_pressed:
    with st.spinner("Fetching data and processing analysis..."):
        # Call your custom function with the user inputs
        result = fetch_and_process_video(video_id_val.strip(), query_text_val.strip())
        
        # Store output in session state to render inside the text_area automatically
        st.session_state.analysis_result = result

# 3. Readonly Text Area in the next row (Bound to session_state)
st.text_area(
    "Analysis Output",
    value=st.session_state.analysis_result,
    height=200,
    disabled=True,
    label_visibility="collapsed"
)

# 4. Right-aligned Red Clear Button below text area
col_space, col_clear = st.columns([7, 1.5])
with col_clear:
    st.button("Clear", on_click=clear_all, use_container_width=True)