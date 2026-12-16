
from langchain.tools import tool


@tool
def create_study_plan(
    subjects: str,
    hours_per_day: float,
    days: int = 7
) -> str:
    """
    Create a daily or weekly study plan.

    Args:
        subjects: Comma-separated subject names.
        hours_per_day: Available study hours per day.
        days: Number of days for the study plan.
    """

    subject_list = [
        subject.strip()
        for subject in subjects.split(",")
        if subject.strip()
    ]

    if not subject_list:
        return "Please provide at least one subject."

    if hours_per_day <= 0 or hours_per_day > 16:
        return "Study hours must be between 0 and 16."

    if days < 1 or days > 30:
        return "Days must be between 1 and 30."

    total_hours = hours_per_day * days
    hours_per_subject = total_hours / len(subject_list)

    result = "\nSTUDENT STUDY PLAN\n"
    result += "====================\n"

    result += f"Subjects: {', '.join(subject_list)}\n"
    result += f"Days: {days}\n"
    result += f"Daily Study Hours: {hours_per_day}\n"
    result += f"Total Study Hours: {total_hours}\n\n"

    result += "SUBJECT ALLOCATION\n"

    for subject in subject_list:
        result += (
            f"- {subject}: "
            f"{hours_per_subject:.2f} total hours\n"
        )

    result += "\nDAILY ROUTINE\n"

    daily_subject_hours = hours_per_day / len(subject_list)

    for subject in subject_list:
        result += (
            f"- {subject}: "
            f"{daily_subject_hours:.2f} hours daily\n"
        )

    result += "\nRecommendation: Take short breaks between study sessions."

    return result
