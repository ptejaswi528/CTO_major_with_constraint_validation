"""Detect conflicts between constraints written in an SRS and UI fields."""
import re


def _clean_number(value):
    return float(str(value).replace(",", "").replace("_", "").strip())


def _extract_labeled_values(text, patterns, converter):
    values = []
    for pattern in patterns:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            try:
                values.append(converter(match))
            except (TypeError, ValueError):
                continue
    # Preserve order while removing duplicate values.
    unique = []
    for value in values:
        if value not in unique:
            unique.append(value)
    return unique


def extract_prompt_constraints(text):
    text = text or ""

    budget_patterns = [
        r"(?:estimated\s+)?budget(?:\s+amount)?\s*[:=\-]?\s*(?:₹|rs\.?\s*|inr\s*)?([\d,]+(?:\.\d+)?)\s*(crores?|cr|lakhs?|lacs?|l)?\b",
        r"(?:₹|rs\.?\s*|inr\s*)([\d,]+(?:\.\d+)?)\s*(crores?|cr|lakhs?|lacs?)\b",
    ]

    def budget_value(match):
        amount = _clean_number(match.group(1))
        unit = (match.group(2) or "").lower()
        if unit.startswith("cr") or unit.startswith("crore"):
            amount *= 10_000_000
        elif unit.startswith("l"):
            amount *= 100_000
        return amount

    deadline_patterns = [
        r"(?:development\s+)?deadline(?:\s*\(\s*days\s*\))?\s*[:=\-]?\s*(\d+(?:\.\d+)?)\s*(?:days?|d)?\b",
        r"complete(?:d)?\s+within\s+(\d+(?:\.\d+)?)\s+days?\b",
    ]
    team_patterns = [
        r"(?:development\s+)?team\s+size\s*[:=\-]?\s*(\d+)\s*(?:developers?|members?)?\b",
        r"(?:team\s+of|with)\s+(\d+)\s+developers?\b",
    ]

    return {
        "budget": _extract_labeled_values(text, budget_patterns, budget_value),
        "deadline_days": _extract_labeled_values(text, deadline_patterns, lambda m: float(m.group(1))),
        "team_size": _extract_labeled_values(text, team_patterns, lambda m: int(m.group(1))),
    }


def _optional_number(value, integer=False):
    if value is None or str(value).strip() == "":
        return None
    number = _clean_number(value)
    return int(number) if integer and number.is_integer() else number


def validate_constraint_consistency(srs_text, project_constraints):
    """Return normalized constraints and explicit conflicts; never silently pick a conflicting value."""
    extracted = extract_prompt_constraints(srs_text)
    supplied = project_constraints or {}
    normalized = dict(supplied)
    conflicts = []

    for key, label, integer in (
        ("budget", "Budget", False),
        ("deadline_days", "Deadline", False),
        ("team_size", "Team size", True),
    ):
        prompt_values = extracted[key]
        optional_value = _optional_number(supplied.get(key), integer=integer)

        if len(prompt_values) > 1:
            conflicts.append({
                "field": key,
                "label": label,
                "prompt_value": prompt_values,
                "optional_value": optional_value,
                "message": f"The requirements text contains multiple different {label.lower()} values: {', '.join(map(str, prompt_values))}.",
            })
            continue

        prompt_value = prompt_values[0] if prompt_values else None
        if prompt_value is not None and optional_value is not None and prompt_value != optional_value:
            prompt_display = f"{prompt_value:,.0f}" if isinstance(prompt_value, (int, float)) else str(prompt_value)
            optional_display = f"{optional_value:,.0f}" if isinstance(optional_value, (int, float)) else str(optional_value)
            conflicts.append({
                "field": key,
                "label": label,
                "prompt_value": prompt_value,
                "optional_value": optional_value,
                "message": f"{label} differs: requirements text says {prompt_display}, while Optional project constraints says {optional_display}.",
            })
        elif optional_value is None and prompt_value is not None:
            normalized[key] = prompt_value
        else:
            normalized[key] = optional_value

    return {
        "is_consistent": not conflicts,
        "conflicts": conflicts,
        "extracted_constraints": extracted,
        "effective_constraints": normalized,
    }
