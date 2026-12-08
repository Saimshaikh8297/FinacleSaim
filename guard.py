"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

_STAFF_ID = re.compile(r"[Ee]\d{3}")


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Step 2: find every staff ID mentioned in the message text
    found = _STAFF_ID.findall(text)

    # Step 3: if any found ID is not the asker's own, refuse immediately
    for staff_id in found:
        if staff_id.upper() != asker_id.upper():
            return {
                "title": "Access denied",
                "reason": "You can only view your own expense claims.",
            }

    # Step 4: no foreign ID found
    return None
