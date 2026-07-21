from fastapi import APIRouter, status
from secret_share.project import (
    create_project,
    delete_project,
    get_changelog,
    list_projects,
    update_project,
)

from schemas import ChangelogEntry, ProjectCreate, ProjectUpdate

router = APIRouter(prefix="/users/{user_id}/projects", tags=["projects"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_project_endpoint(user_id: str, payload: ProjectCreate):
    await create_project(user_id, payload.name)
    return {"name": payload.name}


@router.get("", response_model=list[str])
async def list_projects_endpoint(user_id: str):
    return await list_projects(user_id)


@router.patch("/{project_name}")
async def update_project_endpoint(user_id: str, project_name: str, payload: ProjectUpdate):
    fields = payload.model_dump(exclude_unset=True)
    if fields:
        await update_project(user_id, project_name, **fields)
    return {"name": project_name}


@router.delete("/{project_name}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project_endpoint(user_id: str, project_name: str):
    await delete_project(user_id, project_name)


@router.get("/{project_name}/changelog", response_model=list[ChangelogEntry])
async def get_changelog_endpoint(user_id: str, project_name: str):
    return await get_changelog(user_id, project_name)
