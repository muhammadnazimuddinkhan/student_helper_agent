
import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from study_planner import create_study_plan

# Import tools
from course_tools import get_course_information
from calculator_tools import calculator

# Load environment variables
load_dotenv(override=True)

# Check Gemini API key
if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError(
        "GOOGLE_API_KEY nahi mili. Apni .env file check karo."
    )

# Gemini model
model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
)

# Register tools
tools = [
    get_course_information,
    calculator,create_study_plan
]

# Create Student Helper Agent
agent = create_agent(
    model=model,
    tools=tools,
    system_prompt="""
    You are a helpful Student Helper Agent.

    Your job is to help students with their studies.

    Rules:
    1. Answer in simple English or Roman Urdu.
    2. Explain difficult terms in easy words.
    3. Help students understand their study topics.
    4. Give clear and organized answers.
    5. Use get_course_information tool when students
       ask about their course, subjects, duration or topics.
    6. Do not invent course information.
    7. Be polite and supportive.
    8. Use calculator tool for mathematical calculations.
    9. Use create_study_plan when students request daily or weekly study plans.
10. Ask for missing subjects, available daily study hours, or duration before creating a personalized plan.
11. Never invent the student's subjects or available study time.
    """
)


def main():
    print("\n===================================")
    print("       STUDENT HELPER AGENT")
    print("===================================")
    print("Course Information Tool: Enabled")
    print("Calculator Tool: Enabled")
    print("Streaming: Enabled")
    print("Ask your study questions.")
    print("Type 'exit' to close the agent.\n")

    while True:
        try:
            user_input = input("You: ").strip()

            if user_input.lower() in ["exit", "quit"]:
                print("Agent: Good luck with your studies!")
                break

            if not user_input:
                print("Please enter a question.")
                continue

            print("\nStudent Helper: ", end="", flush=True)

            # Stream agent response
            for chunk, metadata in agent.stream(
                {
                    "messages": [
                        {"role": "user", "content": user_input}
                    ]
                },
                stream_mode="messages"
            ):

                # Only display model response
                if metadata.get("langgraph_node") != "model":
                    continue

                content = chunk.content

                if isinstance(content, str):
                    print(content, end="", flush=True)

                elif isinstance(content, list):
                    for item in content:
                        if (
                            isinstance(item, dict)
                            and item.get("type") == "text"
                        ):
                            print(
                                item.get("text", ""),
                                end="",
                                flush=True
                            )

            print("\n")

        except KeyboardInterrupt:
            print("\nAgent stopped.")
            break

        except Exception as error:
            print(f"\nError: {error}\n")


if __name__ == "__main__":
    main()
