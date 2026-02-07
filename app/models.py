from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import date


class PlaceBase(SQLModel):
    external_id: int
    notes: Optional[str] = None
    is_visited: bool = False


class Place(PlaceBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="project.id")
    project: "Project" = Relationship(back_populates="places")


class ProjectBase(SQLModel):
    name: str
    description: Optional[str] = None
    start_date: Optional[date] = None


class Project(ProjectBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    is_completed: bool = False

    places: List["Place"] = Relationship(
        back_populates="project",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"},
    )


class ProjectCreate(ProjectBase):
    initial_places: Optional[List[PlaceBase]] = []


class PlaceRead(PlaceBase):
    id: int
    project_id: int


class ProjectRead(ProjectBase):
    id: int
    is_completed: bool
    places: List[PlaceRead] = []


class ProjectUpdate(SQLModel):
    name: Optional[str] = None
    description: Optional[str] = None
    start_date: Optional[date] = None


class PlaceUpdate(SQLModel):
    notes: Optional[str] = None
    is_visited: Optional[bool] = None
