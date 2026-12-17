
import streamlit as st
import requests

from guardrails import (
    validate_user_input,
    validate_agent_output
)

# FastAPI backend URL
BACKEND_URL = "http://127.0.0.1:8000/chat"


# Streamlit page settings
st.set_page_config(
    page_title="Student Helper AI",
    page_icon="🎓",
    layout="centered"
)


# Convert response content into readable text
def get_response_text(content):

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = []

        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))

        return "\n".join(text_parts)

    return str(content)


# Initialize chat history
if "agent_messages" not in st.session_state:
    st.session_state.agent_messages = []


# Sidebar
with st.sidebar:
    st.title("🎓 Student Helper AI")

    st.write("Your personal AI study assistant.")

    st.divider()

    st.subheader("Available Tools")
    st.success("📚 Course Information")
    st.success("🧮 Calculator")
    st.success("📅 Study Planner")

    st.divider()

    st.info("Backend: FastAPI")

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.agent_messages = []
        st.rerun()


# Main heading
st.title("🎓 Student Helper Agent")

st.write(
    "Assalam-o-Alaikum! Main aapka AI study assistant hoon. "
    "Aap mujhse apne studies ke baare mein kuch bhi pooch sakte hain."
)

st.divider()


# Display previous conversation
for message in st.session_state.agent_messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input
user_input = st.chat_input(
    "Apna study question yahan likhein..."
)


# Process user question
if user_input:

    is_valid, validated_input = validate_user_input(user_input)

    if not is_valid:
        st.warning(validated_input)
        st.stop()

    # Save user message
    st.session_state.agent_messages.append({
        "role": "user",
        "content": validated_input
    })

    with st.chat_message("user"):
        st.markdown(validated_input)

    with st.chat_message("assistant"):

        with st.spinner("Student Helper soch raha hai..."):

            try:
                # Send request to FastAPI backend
                response = requests.post(
                    BACKEND_URL,
                    json={"message": validated_input},
                    timeout=120
                )

                response.raise_for_status()

                result = response.json()

                answer = result.get("answer", "")

                # Output Guardrail
                is_valid, validated_output = validate_agent_output(
                    answer
                )

                if is_valid:

                    st.markdown(validated_output)

                    # Save assistant response
                    st.session_state.agent_messages.append({
                        "role": "assistant",
                        "content": validated_output
                    })

                else:
                    st.warning(validated_output)

                    st.session_state.agent_messages.append({
                        "role": "assistant",
                        "content": validated_output
                    })

            except requests.exceptions.ConnectionError:

                st.error(
                    "FastAPI backend connect nahi ho raha. "
                    "Pehle backend server start karein."
                )

            except requests.exceptions.Timeout:

                st.error(
                    "Backend response mein time lag raha hai. "
                    "Dobara try karein."
                )

            except requests.exceptions.HTTPError as error:

                try:
                    error_detail = response.json().get(
                        "detail",
                        str(error)
                    )
                except ValueError:
                    error_detail = str(error)

                st.error(f"Backend Error: {error_detail}")

            except Exception as error:

                st.error(f"Error: {error}")
