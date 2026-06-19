from typing import Optional, List

from sqlalchemy.orm import Session

from src.core.exceptions import NotFoundException, ForbiddenException
from src.database.models import Project, User
from src.database.repository import ProjectRepository


class ProjectService:
    def __init__(self, db: Session):
        self.project_repo = ProjectRepository(db)

    def get_user_projects(
        self, owner_id: int, skip: int = 0, limit: int = 100
    ) -> List[Project]:
        return self.project_repo.get_by_owner(owner_id, skip=skip, limit=limit)

    def get_project(self, project_id: int, user: User) -> Project:
        project = self.project_repo.get_by_id(project_id)
        if not project:
            raise NotFoundException(detail="Project not found")
        if project.owner_id != user.id:
            raise ForbiddenException(detail="Not authorized to access this project")
        return project

    def create_project(
        self, name: str, description: Optional[str], owner_id: int
    ) -> Project:
        return self.project_repo.create(
            name=name, description=description, owner_id=owner_id
        )

    def update_project(
        self, project_id: int, name: str, description: Optional[str], user: User
    ) -> Project:
        project = self.get_project(project_id, user)
        return self.project_repo.update(project, name=name, description=description)

    def delete_project(self, project_id: int, user: User) -> None:
        project = self.get_project(project_id, user)
        self.project_repo.delete(project)
