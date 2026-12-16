
import os
import streamlit as st
from guardrails import validate_user_input, validate_agent_output

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.messages import HumanMessage, AIMessage

from course_tools import get_course_information
from calculator_tools import calculator
from study_planner import create_study_plan


# Load environment variables
load_dotenv(override=True)


# Streamlit page settings
st.set_page_config(
    page_title="Student Helper AI",
    page_icon="🎓",
    layout="centered"
)


# Check Gemini API key
if not os.getenv("GOOGLE_API_KEY"):
    st.error("GOOGLE_API_KEY nahi mili. Apni .env file check karein.")
    st.stop()


# Create Gemini model
model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
)


# Register tools
tools = [
    get_course_information,
    calculator,
    create_study_plan
]


# Create AI Agent
agent = create_agent(
    model=model,
    tools=tools,
    system_prompt="""
    You are a helpful Student Helper Agent.

    Your job is to help students with their studies.

    Rules:
    1. Answer in simple English or Roman Urdu.
    2. Explain difficult terms in easy words.
    3. Help students understand study topics.
    4. Give clear and organized answers.
    5. Use get_course_information for course questions.
    6. Do not invent course information.
    7. Be polite and supportive.
    8. Use calculator for mathematical calculations.
    9. Use create_study_plan for study plans.
    10. Ask for missing subjects, daily study hours,
        or duration before creating a personalized plan.
    11. Never invent the student's subjects or available study time.
    """
)


# Convert AI response content into readable text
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

    if isinstance(message, HumanMessage):
        with st.chat_message("user"):
            st.markdown(get_response_text(message.content))

    elif isinstance(message, AIMessage):
        response_text = get_response_text(message.content)

        if response_text:
            with st.chat_message("assistant"):
                st.markdown(response_text)


# Chat input
user_input = st.chat_input("Apna study question yahan likhein...")





if user_input:

    is_valid, validated_input = validate_user_input(user_input)

    if not is_valid:
        st.warning(validated_input)
        st.stop()

    user_input = validated_input

    with st.chat_message("user"):
        st.markdown(user_input)

    st.session_state.agent_messages.append(
        HumanMessage(content=user_input)
    )

    with st.chat_message("assistant"):
        with st.spinner("Student Helper soch raha hai..."):
            try:
                result = agent.invoke({
                    "messages": st.session_state.agent_messages
                })

                st.session_state.agent_messages = result["messages"]

                final_message = next(
                    (
                        message
                        for message in reversed(result["messages"])
                        if isinstance(message, AIMessage)
                        and get_response_text(message.content).strip()
                    ),
                    None
                )

                if final_message:
                    response = get_response_text(final_message.content)

                    # Apply Output Guardrail
                    is_valid, validated_output = validate_agent_output(response)

                    if is_valid:
                        st.markdown(validated_output)
                    else:
                        st.warning(validated_output)

                else:
                    st.warning("Agent se response nahi mila.")

            except Exception as error:
                st.error(f"Error: {error}")

                
