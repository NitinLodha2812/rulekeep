def build_prompt(task, skill_text=None):
    parts = []
    if skill_text:
        parts.append(skill_text)
    parts.append("Task input:\n" + task["input"])
    parts.append("Question: " + task["question"])
    return "\n\n".join(parts)
