import math

def optimize_schedule(tasks,developers):
    if not tasks:
        raise ValueError("No tasks provided.")
    developer_map={
        dev.developer_id:dev 
        for dev in developers
    }
    task_map={
        task["task_id"]:task 
        for task in tasks 
    }
    if len(task_map)!=len(tasks):
        raise ValueError("Duplicate task IDs found.")
    developer_available={
        dev.developer_id:0.0 
        for dev in developers 
    }
    task_finish={}
    scheduled_tasks = []
    pending = tasks.copy()

    while pending:
        progress = False

        for task in pending[:]:
            task_id = task["task_id"]
            dependencies = task.get("dependencies", [])

            missing = [
                dep for dep in dependencies
                if dep not in task_map
            ]

            if missing:
                raise ValueError(
                    f"Missing dependencies for {task_id}: {missing}"
                )

            if not all(dep in task_finish for dep in dependencies):
                continue

            developer_id = task.get("assigned_developer_id")

            if developer_id not in developer_map:
                raise ValueError(
                    f"No valid developer assigned to {task_id}"
                )

            developer = developer_map[developer_id]

            effort_hours = (
                task["estimated_duration_days"] * 8
            )

            duration_days = (
                effort_hours /
                developer.availability_hours_per_day
            )

            dependency_finish = max(
                [task_finish[dep] for dep in dependencies],
                default=0.0
            )

            start_day = max(
                dependency_finish,
                developer_available[developer_id]
            )

            end_day = start_day + duration_days

            scheduled_tasks.append({
                **task,
                "start_day": round(start_day, 2),
                "end_day": round(end_day, 2),
                "scheduled_duration_days": round(duration_days, 2)
            })

            task_finish[task_id] = end_day
            developer_available[developer_id] = end_day

            pending.remove(task)
            progress = True

        if not progress:
            raise ValueError(
                "Circular task dependencies detected."
            )

    return {
        "scheduled_tasks": scheduled_tasks,
        "total_project_duration_days": round(
            max(task_finish.values()), 2
        )
    }
