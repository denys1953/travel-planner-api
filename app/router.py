from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from app.database import get_session
from app.models import (
    ProjectCreate,
    PlaceUpdate,
    PlaceBase,
    ProjectUpdate,
    ProjectRead,
    PlaceRead
)
from app import services

router = APIRouter()


@router.post(
    "/projects", response_model=ProjectRead, status_code=201, tags=["Projects"]
)
async def create_project(data: ProjectCreate, session: Session = Depends(get_session)):
    return await services.create_project_with_places(session, data)


@router.get("/projects", response_model=List[ProjectRead], tags=["Projects"])
def list_projects(
    offset: int = 0, limit: int = 10, session: Session = Depends(get_session)
):
    return services.get_projects(session, offset, limit)


@router.get("/projects/{project_id}", response_model=ProjectRead, tags=["Projects"])
def get_project(project_id: int, session: Session = Depends(get_session)):
    project = services.get_project_by_id(session, project_id)  # Виклик сервісу
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.patch("/projects/{project_id}", response_model=ProjectRead, tags=["Projects"])
def update_project(
    project_id: int, data: ProjectUpdate, session: Session = Depends(get_session)
):
    return services.update_project(session, project_id, data)


@router.delete("/projects/{project_id}", tags=["Projects"])
def delete_project(project_id: int, session: Session = Depends(get_session)):
    services.delete_project_logic(session, project_id)
    return {"detail": "Deleted"}


@router.get(
    "/projects/{project_id}/places", response_model=List[PlaceRead], tags=["Places"]
)
def list_places(project_id: int, session: Session = Depends(get_session)):
    return services.get_places_for_project(session, project_id)


@router.get(
    "/projects/{project_id}/places/{place_id}",
    response_model=PlaceRead,
    tags=["Places"],
)
def get_place(project_id: int, place_id: int, session: Session = Depends(get_session)):
    return services.get_place_in_project(session, project_id, place_id)


@router.post(
    "/projects/{project_id}/places",
    response_model=PlaceRead,
    status_code=201,
    tags=["Places"],
)
async def add_place(
    project_id: int, data: PlaceBase, session: Session = Depends(get_session)
):
    return await services.add_place_to_project(session, project_id, data)


@router.patch(
    "/projects/{project_id}/places/{place_id}",
    response_model=PlaceRead,
    tags=["Places"],
)
def update_place(
    project_id: int,
    place_id: int,
    data: PlaceUpdate,
    session: Session = Depends(get_session),
):
    return services.update_place_in_project(session, project_id, place_id, data)
