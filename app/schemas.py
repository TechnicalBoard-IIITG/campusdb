from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

CATEGORIES = (
    "Systems",
    "Machine Learning",
    "Web Development",
    "Mobile Development",
    "Cybersecurity",
    "Other",
)
STATUSES = ("Planned", "In Progress", "Completed")

Category = Literal[
    "Systems",
    "Machine Learning",
    "Web Development",
    "Mobile Development",
    "Cybersecurity",
    "Other",
]
Status = Literal["Planned", "In Progress", "Completed"]


class Strict(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class ProjectMetadata(Strict):
    technologies: list[str] = Field(default_factory=list, max_length=20)
    github: str | None = Field(default=None, pattern=r"^https?://\S+$", max_length=300)
    tags: list[str] = Field(default_factory=list, max_length=20)


class ProjectCreate(Strict):
    name: str = Field(min_length=3, max_length=120)
    description: str = Field(default="", max_length=2000)
    category: Category
    status: Status = "Planned"
    owner_id: int | None = Field(default=None, ge=1)
    metadata: ProjectMetadata | None = None


class ProjectUpdate(Strict):
    name: str | None = Field(default=None, min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    category: Category | None = None
    status: Status | None = None
    owner_id: int | None = Field(default=None, ge=1)
    metadata: ProjectMetadata | None = None


class StudentCreate(Strict):
    full_name: str = Field(min_length=2, max_length=100)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=200)
    branch: str = Field(min_length=2, max_length=40)
    year: int = Field(ge=1, le=5)


class FirstProject(Strict):
    name: str = Field(min_length=3, max_length=120)
    description: str = Field(default="", max_length=2000)
    category: Category


class StudentWithProject(Strict):
    student: StudentCreate
    project: FirstProject
