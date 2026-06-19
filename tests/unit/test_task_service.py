import pytest
from unittest.mock import MagicMock
from datetime import date

from src.services.task_service import TaskService
from src.core.exceptions import NotFoundException, ForbiddenException
from src.database.models import Task, User, Project, TaskStatus


class TestTaskService:
    def setup_method(self):
        self.db = MagicMock()
        self.service = TaskService(self.db)
        self.user = MagicMock(spec=User)
        self.user.id = 1

    def _mock_project(self, owner_id: int = 1) -> MagicMock:
        project = MagicMock(spec=Project)
        project.id = 1
        project.owner_id = owner_id
        return project

    def _mock_task(self, project: MagicMock) -> MagicMock:
        task = MagicMock(spec=Task)
        task.project_id = project.id
        task.project = project
        return task

    def test_get_tasks_by_project(self):
        project = self._mock_project()
        self.service.project_repo.get_by_id = MagicMock(return_value=project)
        tasks = [MagicMock(spec=Task)]
        self.service.task_repo.get_by_project = MagicMock(return_value=tasks)

        result = self.service.get_tasks_by_project(1, self.user)

        assert len(result) == 1

    def test_get_task_success(self):
        project = self._mock_project()
        task = self._mock_task(project)
        self.service.task_repo.get_by_id = MagicMock(return_value=task)

        result = self.service.get_task(1, self.user)

        assert result == task

    def test_get_task_not_found(self):
        self.service.task_repo.get_by_id = MagicMock(return_value=None)

        with pytest.raises(NotFoundException):
            self.service.get_task(999, self.user)

    def test_get_task_forbidden(self):
        project = self._mock_project(owner_id=999)
        task = self._mock_task(project)
        self.service.task_repo.get_by_id = MagicMock(return_value=task)

        with pytest.raises(ForbiddenException):
            self.service.get_task(1, self.user)

    def test_create_task(self):
        project = self._mock_project()
        self.service.project_repo.get_by_id = MagicMock(return_value=project)
        task = MagicMock(spec=Task)
        self.service.task_repo.create = MagicMock(return_value=task)

        result = self.service.create_task(
            title="Task",
            description="Desc",
            status=TaskStatus.TODO,
            due_date=date(2025, 12, 31),
            project_id=1,
            user=self.user,
        )

        assert result == task

    def test_update_task(self):
        project = self._mock_project()
        task = self._mock_task(project)
        self.service.task_repo.get_by_id = MagicMock(return_value=task)
        self.service.task_repo.update = MagicMock(return_value=task)

        result = self.service.update_task(
            task_id=1,
            title="Updated",
            description="New",
            status=TaskStatus.DONE,
            due_date=None,
            user=self.user,
        )

        assert result == task

    def test_delete_task(self):
        project = self._mock_project()
        task = self._mock_task(project)
        self.service.task_repo.get_by_id = MagicMock(return_value=task)
        self.service.task_repo.delete = MagicMock()

        self.service.delete_task(1, self.user)

        self.service.task_repo.delete.assert_called_once_with(task)
