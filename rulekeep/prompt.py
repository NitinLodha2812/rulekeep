# the same last line in every condition so a short skill is never judged on format
ANSWER_LINE = "Reply with only the final answer and nothing else."


def build_prompt(task, skill_text=None):
    parts = []
    if skill_text:
        parts.append(skill_text)
    parts.append("Task input:\n" + task["input"])
    parts.append("Question: " + task["question"])
    parts.append(ANSWER_LINE)
    return "\n\n".join(parts)
