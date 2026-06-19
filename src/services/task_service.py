from typing import Optional, List
from datetime import date

from sqlalchemy.orm import Session

from src.core.exceptions import NotFoundException, ForbiddenException
from src.database.models import Task, User, TaskStatus
from src.database.repository import TaskRepository, ProjectRepository


class TaskService:
    def __init__(self, db: Session):
        self.task_repo = TaskRepository(db)
        self.project_repo = ProjectRepository(db)

    def _verify_project_ownership(self, project_id: int, user: User):
        project = self.project_repo.get_by_id(project_id)
        if not project:
            raise NotFoundException(detail="Project not found")
        if project.owner_id != user.id:
            raise ForbiddenException(detail="Not authorized to access this project")
        return project

    def get_tasks_by_project(self, project_id: int, user: User) -> List[Task]:
        self._verify_project_ownership(project_id, user)
        return self.task_repo.get_by_project(project_id)

    def get_task(self, task_id: int, user: User) -> Task:
        task = self.task_repo.get_by_id(task_id)
        if not task:
            raise NotFoundException(detail="Task not found")
        # Use eagerly loaded project if available, otherwise query
        project = task.project if task.project else self.project_repo.get_by_id(task.project_id)
        if not project:
            raise NotFoundException(detail="Project not found")
        if project.owner_id != user.id:
            raise ForbiddenException(detail="Not authorized to access this project")
        return task

    def create_task(
        self,
        title: str,
        description: Optional[str],
        status: TaskStatus,
        due_date: Optional[date],
        project_id: int,
        user: User,
    ) -> Task:
        self._verify_project_ownership(project_id, user)
        return self.task_repo.create(
            title=title,
            description=description,
            status=status,
            due_date=due_date,
            project_id=project_id,
        )

    def update_task(
        self,
        task_id: int,
        title: str,
        description: Optional[str],
        status: TaskStatus,
        due_date: Optional[date],
        user: User,
    ) -> Task:
        task = self.get_task(task_id, user)
        return self.task_repo.update(
            task, title=title, description=description, status=status, due_date=due_date
        )

    def delete_task(self, task_id: int, user: User) -> None:
        task = self.get_task(task_id, user)
        self.task_repo.delete(task)
