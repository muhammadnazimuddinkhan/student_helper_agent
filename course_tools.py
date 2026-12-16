
from langchain.tools import tool
from course_data import course_info


@tool
def get_course_information(query: str) -> str:
    """
    Get information about the student's course, duration,
    subjects, and topics.
    """

    query = query.lower().strip()

    # Course overview
    if any(word in query for word in ["course", "duration", "overview"]):
        subjects = ", ".join(course_info["subjects"])

        return (
            f"Course Name: {course_info['course_name']}\n"
            f"Duration: {course_info['duration']}\n"
            f"Subjects: {subjects}"
        )

    # Search for a subject and its topics
    for subject, topics in course_info["topics"].items():
        if subject.lower() in query:
            return (
                f"Subject: {subject}\n"
                f"Topics: {', '.join(topics)}"
            )

    # Search for a topic
    for subject, topics in course_info["topics"].items():
        for topic in topics:
            if topic.lower() in query:
                return (
                    f"Topic: {topic}\n"
                    f"Subject: {subject}"
                )

    return (
        "Course information not found. "
        "Available subjects: "
        + ", ".join(course_info["subjects"])
    )
