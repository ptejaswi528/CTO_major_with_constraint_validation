# AI Virtual CTO — Complete workspace upgrade

This upgrade is based on `CTO_major_repository_fix` and preserves the existing Flask/React application structure and workflows.

## Included changes

### 1. Complete activity history
- Saves SRS analyses (including the extracted source text, with a 1,000,000-character safety cap), repository inspection reports, what-if simulation results and CTO chat threads.
- Chat turns update the same conversation record when a conversation ID is supplied.
- History records are scoped to the authenticated user.
- History supports listing, reopening and deleting saved records.
- The Dashboard reads recent activity and counts from the History API.

### 2. Requirement report quality
- Improved SRS extraction instructions to produce atomic, testable, source-grounded requirements.
- Requirement items can include priority and acceptance criteria.
- Improved validation output with project-specific strengths, findings, missing areas, suggested requirements, clarification questions and prioritized next steps.
- Requirements page now presents the report as readable sections instead of a raw JSON dump.

### 3. Technology decision report
- Improved candidate discovery to explain project fit, requirement references, limitations and best-fit situations.
- Improved weighted evaluation rationale and trade-off explanations.
- Ranking output now preserves per-criterion ratings, strengths, trade-offs, best-fit explanation and requirement fit through Pydantic validation.
- Technology page displays the recommendation rationale and criterion scores.

### 4. What-if simulator
- Improved the CTO decision prompt to compare the baseline and changed constraints, explain capacity assumptions, identify affected phases and risks, and make specific recommendations.
- Adds an explicit planning-estimate caveat to the capacity calculation.
- Simulator page displays the verdict, capacity, technology and architecture decisions, feature trade-offs, risks, actions, revised tasks and final CTO recommendation.

### 5. Dashboard
- Reworked the overview into a project intelligence workspace with live History counts, current project indicators, quick actions, recent activity and session status.

## Backend storage
- History is stored in MongoDB collection `auth_db.analysis_history`.
- Authentication is required for the analysis, repository, simulation, chat and history endpoints in this version.
- MongoDB must be reachable and the user must be logged in for saving and loading history.

## Run

Backend (PowerShell):

```powershell
cd C:\Users\pteja\OneDrive\Desktop\CTO_major\backend
.\venv\Scripts\Activate.ps1
py app.py
```

Frontend (new terminal):

```powershell
cd C:\Users\pteja\OneDrive\Desktop\CTO_major\frontend
npm install
npm run dev
```

## Validation performed in the packaging environment
- Python source compilation passed (`python -m compileall`).
- A live Flask/Gemini/MongoDB integration test could not be run because those backend packages/services and the user's credentials are not available in the packaging environment.
- A Vite production build could not be run because frontend dependency installation did not complete in the packaging environment. Run `npm install` and `npm run build` locally to verify the frontend bundle.
- Existing History entries created by the previous version remain in the same MongoDB collection. Older records may not contain source-document text or the newer report fields.
