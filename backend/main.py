
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from course_tools import get_course_information
from calculator_tools import calculator
from study_planner import create_study_plan
from guardrails import validate_user_input, validate_agent_output


load_dotenv(override=True)

app = FastAPI(
    title="Student Helper Agent API",
    description="Backend API for Student Helper Agent",
    version="1.0.0"
)


# Request model
class ChatRequest(BaseModel):
    message: str


# Check API key
if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY .env file mein nahi mili.")


# Gemini model
model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite"
)


# Register tools
tools = [
    get_course_information,
    calculator,
    create_study_plan
]


# Create backend agent
agent = create_agent(
    model=model,
    tools=tools,
    system_prompt="""
    You are a helpful Student Helper Agent.

    Rules:
    1. Answer in simple English or Roman Urdu.
    2. Explain difficult terms in easy words.
    3. Help students understand their study topics.
    4. Use course information tool for course questions.
    5. Do not invent course information.
    6. Use calculator for mathematical calculations.
    7. Use study planner for study plan requests.
    8. Ask for missing information before making a study plan.
    9. Be polite and supportive.
    """
)


@app.get("/")
def home():
    return {
        "status": "success",
        "message": "Student Helper Agent Backend is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "backend": "FastAPI"
    }


@app.post("/chat")
def chat(request: ChatRequest):

    # Input Guardrail
    is_valid, validated_input = validate_user_input(
        request.message
    )

    if not is_valid:
        raise HTTPException(
            status_code=400,
            detail=validated_input
        )

    try:
        # Run AI Agent
        result = agent.invoke({
            "messages": [
                {"role": "user", "content": validated_input}
            ]
        })

        # Get final AI response
        messages = result["messages"]

        final_message = next(
            (
                msg for msg in reversed(messages)
                if getattr(msg, "type", "") == "ai"
            ),
            None
        )

        if not final_message:
            raise HTTPException(
                status_code=500,
                detail="Agent se response nahi mila."
            )

        response = final_message.content

        if isinstance(response, list):
            response = "\n".join(
                item.get("text", "")
                for item in response
                if isinstance(item, dict)
                and item.get("type") == "text"
            )

        # Output Guardrail
        is_valid, validated_output = validate_agent_output(
            response
        )

        if not is_valid:
            raise HTTPException(
                status_code=500,
                detail=validated_output
            )

        return {
            "status": "success",
            "question": validated_input,
            "answer": validated_output
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Agent error: {str(error)}"
        )
