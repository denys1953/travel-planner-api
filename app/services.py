from sqlalchemy.orm import selectinload
from sqlmodel import Session, select
from fastapi import HTTPException
from app.models import (
    Project,
    Place,
    ProjectCreate,
    PlaceBase,
    PlaceUpdate,
    ProjectUpdate,
)
from app.integrations import validate_artwork


def sync_project_completion(session: Session, project: Project):
    session.refresh(project)
    if not project.places:
        project.is_completed = False
    else:
        project.is_completed = all(p.is_visited for p in project.places)
    session.add(project)
    session.commit()
    session.refresh(project)


async def create_project_with_places(session: Session, data: ProjectCreate):
    if data.initial_places and len(data.initial_places) > 10:
        raise HTTPException(400, "Max 10 places allowed per project")

    project = Project(
        name=data.name, description=data.description, start_date=data.start_date
    )
    session.add(project)
    session.commit()
    session.refresh(project)

    if data.initial_places:
        seen = set()
        for p in data.initial_places:
            if p.external_id in seen:
                continue
            await validate_artwork(p.external_id)
            new_place = Place(**p.model_dump(), project=project)
            session.add(new_place)
            seen.add(p.external_id)
        session.commit()

    session.refresh(project)
    sync_project_completion(session, project)
    return project


def update_project(session: Session, project_id: int, data: ProjectUpdate):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Project not found")

    obj_data = data.model_dump(exclude_unset=True)
    for key, value in obj_data.items():
        setattr(project, key, value)

    session.add(project)
    session.commit()
    session.refresh(project)
    return project


def update_place_in_project(
    session: Session, project_id: int, place_id: int, data: PlaceUpdate
):
    place = get_place_in_project(session, project_id, place_id)
    project = place.project

    if data.notes is not None:
        place.notes = data.notes
    if data.is_visited is not None:
        place.is_visited = data.is_visited

    session.add(place)
    session.commit()

    sync_project_completion(session, project)
    session.refresh(place)
    return place


def delete_project_logic(session: Session, project_id: int):
    project = session.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Project not found")
    if any(p.is_visited for p in project.places):
        raise HTTPException(400, "Cannot delete project with visited places")
    session.delete(project)
    session.commit()


def get_project_by_id(session: Session, project_id: int):
    return session.get(Project, project_id)


def get_projects(session: Session, offset: int = 0, limit: int = 10):
    return session.exec(
        select(Project)
        .offset(offset)
        .limit(limit)
        .options(selectinload(Project.places))  # type: ignore
    ).all()


def get_places_for_project(session: Session, project_id: int):
    project = get_project_by_id(session, project_id)
    if not project:
        raise HTTPException(404, "Project not found")
    return project.places


def get_place_in_project(session: Session, project_id: int, place_id: int):
    project = get_project_by_id(session, project_id)
    if not project:
        raise HTTPException(404, "Project not found")

    place = next(
        (p for p in project.places if p.id == place_id or p.external_id == place_id),
        None,
    )
    if not place:
        raise HTTPException(404, f"Place {place_id} not found in this project")
    return place


async def add_place_to_project(session: Session, project_id: int, data: PlaceBase):
    project = get_project_by_id(session, project_id)
    if not project:
        raise HTTPException(404, "Project not found")

    if len(project.places) >= 10:
        raise HTTPException(400, "Project full")

    if any(p.external_id == data.external_id for p in project.places):
        raise HTTPException(400, "Place already in project")

    await validate_artwork(data.external_id)

    new_place = Place(**data.model_dump(), project_id=project_id)
    session.add(new_place)
    session.commit()
    session.refresh(new_place)

    sync_project_completion(session, project)
    session.refresh(new_place)
    return new_place
