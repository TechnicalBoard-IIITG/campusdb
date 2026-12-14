from fastapi import APIRouter, HTTPException, Query, Response

from app import exercises, queries, services
from app.database import todo
from app.schemas import (
    Category,
    ProjectCreate,
    ProjectUpdate,
    Status,
    StudentCreate,
    StudentWithProject,
)

router = APIRouter(prefix="/api")


@router.get("/health")
def health() -> dict:
    return services.database_health()


# ---------------------------------------------------------------------------
# Projects
# ---------------------------------------------------------------------------


@router.get("/projects")
def get_projects(
    q: str | None = Query(default=None, max_length=100),
    category: Category | None = None,
    status: Status | None = None,
    limit: int = Query(default=200, ge=1, le=500),
) -> list[dict]:
    if q or category or status:
        return queries.search_projects(q, category, status, limit)
    return queries.list_projects(limit)


@router.get("/projects/owners")
def get_project_owners() -> list[dict]:
    return queries.projects_with_owners()


@router.get("/projects/by-technology")
def get_projects_by_technology(tech: str = Query(min_length=1, max_length=50)) -> list[dict]:
    return queries.projects_by_technology(tech)


@router.get("/projects/{project_id}")
def get_project(project_id: int) -> dict:
    project = queries.get_project(project_id)
    if project is None:
        raise HTTPException(status_code=404, detail=f"Project {project_id} does not exist")
    return project


@router.post("/projects", status_code=201)
def add_project(project: ProjectCreate) -> dict:
    # TODO E05: Replace todo("E05") with a call to queries.create_project(...)
    # that passes the validated fields of `project`: name, description, category, status.
    row = todo("E05")
    if project.owner_id is not None:
        row = queries.assign_owner(row["id"], project.owner_id)
    if project.metadata is not None:
        row = queries.set_metadata(row["id"], project.metadata.model_dump())
    return row


@router.patch("/projects/{project_id}")
def edit_project(project_id: int, changes: ProjectUpdate) -> dict:
    fields = changes.model_dump(exclude_unset=True)
    row = None
    core = {
        key: fields[key] for key in ("name", "description", "category", "status") if key in fields
    }
    if core:
        row = queries.update_project(project_id, core)
        if row is None:
            raise HTTPException(status_code=404, detail=f"Project {project_id} does not exist")
    if "owner_id" in fields:
        row = queries.assign_owner(project_id, fields["owner_id"])
    if "metadata" in fields and changes.metadata is not None:
        row = queries.set_metadata(project_id, changes.metadata.model_dump())
    if row is None:
        row = queries.get_project(project_id)
    if row is None:
        raise HTTPException(status_code=404, detail=f"Project {project_id} does not exist")
    return row


@router.delete("/projects/{project_id}", status_code=204)
def remove_project(project_id: int) -> Response:
    if not queries.delete_project(project_id):
        raise HTTPException(status_code=404, detail=f"Project {project_id} does not exist")
    return Response(status_code=204)


# ---------------------------------------------------------------------------
# Students
# ---------------------------------------------------------------------------


@router.get("/students")
def get_students() -> list[dict]:
    return queries.list_students()


@router.post("/students", status_code=201)
def add_student(student: StudentCreate) -> dict:
    return queries.create_student(student.full_name, student.email, student.branch, student.year)


@router.post("/students/with-project", status_code=201)
def add_student_with_project(payload: StudentWithProject) -> dict:
    return queries.create_student_with_project(
        payload.student.model_dump(), payload.project.model_dump()
    )


# ---------------------------------------------------------------------------
# Analytics
# ---------------------------------------------------------------------------


@router.get("/analytics")
def get_analytics() -> dict:
    overview = queries.project_overview()
    return {
        "overview": overview,
        "by_category": queries.category_counts(),
        "by_status": queries.status_counts(),
    }


@router.get("/analytics/technologies")
def get_top_technologies() -> list[dict]:
    return queries.top_technologies()


# ---------------------------------------------------------------------------
# Workshop: exercises, environment, playground
# ---------------------------------------------------------------------------


@router.get("/exercises")
def get_exercises() -> dict:
    return exercises.progress()


@router.post("/exercises/{exercise_id}/verify")
def verify_exercise(exercise_id: str) -> dict:
    exercise = exercises.find(exercise_id)
    if exercise is None:
        raise HTTPException(status_code=404, detail=f"No exercise called {exercise_id}")
    return exercises.verify(exercise)


@router.get("/environment")
def get_environment() -> dict:
    return services.environment()


@router.get("/playground")
def get_playground() -> list[dict]:
    return services.playground()
