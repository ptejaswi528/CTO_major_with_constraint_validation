
def normalize_skills(skills):
    return {skill.strip().lower() for skill in skills}


def assign_tasks_to_developers(tasks, developers):
    if not developers:
        raise ValueError("At least one developer is required.")

    assignments = []

    workload = {
        dev.developer_id: 0
        for dev in developers
    }

    for task in tasks:
        required_skills = normalize_skills(
            task.get("required_skills", [])
        )

        if not required_skills:
            raise ValueError(
                f"Required skills missing for {task['task_id']}"
            )

        estimated_hours = (
            task.get("estimated_duration_days", 1) * 8
        )

        candidates = []

        for dev in developers:
            dev_skills = normalize_skills(dev.skills)

            matching_skills = required_skills & dev_skills

            skill_score = len(matching_skills) / len(required_skills)

            # Normalize workload using daily availability.
            workload_days = (
                workload[dev.developer_id] /
                dev.availability_hours_per_day
            )

            # Balance skill suitability and workload.
            final_score = (
                skill_score * 0.7
                - workload_days * 0.03
            )

            candidates.append(
                (dev, skill_score, final_score)
            )

        candidates.sort(
            key=lambda item: item[2],
            reverse=True
        )

        selected, skill_score, _ = candidates[0]

        workload[selected.developer_id] += estimated_hours

        assignments.append({
            "task_id": task["task_id"],
            "assigned_developer_id": selected.developer_id,
            "assigned_developer_name": selected.name,
            "assignment_reason": (
                f"{skill_score * 100:.0f}% skill match; "
                "workload-adjusted assignment."
            )
        })

    return {
        "assignments": assignments,
        "developer_workload_hours": workload
    }
