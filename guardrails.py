
MAX_INPUT_LENGTH = 2000


def validate_user_input(user_input: str) -> tuple[bool, str]:
    """
    Validate user input before sending it to the AI agent.
    """

    if not isinstance(user_input, str):
        return False, "Invalid input. Please enter text."

    user_input = user_input.strip()

    if not user_input:
        return False, "Please enter a question."

    if len(user_input) > MAX_INPUT_LENGTH:
        return (
            False,
            f"Your message is too long. "
            f"Please keep it under {MAX_INPUT_LENGTH} characters."
        )

    return True, user_input

def validate_agent_output(output: str) -> tuple[bool, str]:
    """
    Validate AI agent response before displaying it.
    """

    if not isinstance(output, str):
        return False, "Invalid response format."

    output = output.strip()

    if not output:
        return False, "Agent could not generate a response."

    if len(output) > 10000:
        return False, "Response is too long to display."

    return True, output

