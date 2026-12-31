# Persistent Virtual CTO History

History is stored in the existing MongoDB `auth_db` database, in a new `analysis_history` collection. Records are scoped to the authenticated user.

Saved activity types:
- `srs_analysis`: typed SRS and uploaded PDF/DOCX analysis results.
- `repository_analysis`: ZIP and folder inspection results.
- `simulation`: what-if scenario and revised-plan results.
- `cto_chat`: full conversation threads, updated as the conversation continues.

API:
- `GET /api/cto/history` — list all saved activity for the signed-in user.
- `GET /api/cto/history/<id>` — reopen a saved result or conversation.
- `DELETE /api/cto/history/<id>` — delete one saved activity.

The analysis, repository inspection, simulation and chat endpoints now require the existing JWT login and save successful results automatically. The frontend adds a History page, recent activity on the dashboard, result restoration for analyses/repositories/simulations, and the ability to continue a saved CTO conversation.

MongoDB must be reachable for saving and loading history. No new Python package is required.
