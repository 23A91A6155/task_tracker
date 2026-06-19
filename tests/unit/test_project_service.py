import pytest
from unittest.mock import MagicMock

from src.services.project_service import ProjectService
from src.core.exceptions import NotFoundException, ForbiddenException
from src.database.models import Project, User


class TestProjectService:
    def setup_method(self):
        self.db = MagicMock()
        self.service = ProjectService(self.db)
        self.user = MagicMock(spec=User)
        self.user.id = 1

    def test_get_user_projects(self):
        projects = [MagicMock(spec=Project), MagicMock(spec=Project)]
        self.service.project_repo.get_by_owner = MagicMock(return_value=projects)

        result = self.service.get_user_projects(owner_id=1)

        assert len(result) == 2
        self.service.project_repo.get_by_owner.assert_called_once_with(1, skip=0, limit=100)

    def test_get_project_success(self):
        project = MagicMock(spec=Project)
        project.owner_id = 1
        self.service.project_repo.get_by_id = MagicMock(return_value=project)

        result = self.service.get_project(1, self.user)

        assert result == project

    def test_get_project_not_found(self):
        self.service.project_repo.get_by_id = MagicMock(return_value=None)

        with pytest.raises(NotFoundException):
            self.service.get_project(999, self.user)

    def test_get_project_forbidden(self):
        project = MagicMock(spec=Project)
        project.owner_id = 999
        self.service.project_repo.get_by_id = MagicMock(return_value=project)

        with pytest.raises(ForbiddenException):
            self.service.get_project(1, self.user)

    def test_create_project(self):
        project = MagicMock(spec=Project)
        self.service.project_repo.create = MagicMock(return_value=project)

        result = self.service.create_project("New Project", "Description", 1)

        assert result == project
        self.service.project_repo.create.assert_called_once_with(
            name="New Project", description="Description", owner_id=1
        )

    def test_update_project_success(self):
        project = MagicMock(spec=Project)
        project.owner_id = 1
        self.service.project_repo.get_by_id = MagicMock(return_value=project)
        self.service.project_repo.update = MagicMock(return_value=project)

        result = self.service.update_project(1, "Updated", "New desc", self.user)

        assert result == project

    def test_delete_project_success(self):
        project = MagicMock(spec=Project)
        project.owner_id = 1
        self.service.project_repo.get_by_id = MagicMock(return_value=project)
        self.service.project_repo.delete = MagicMock()

        self.service.delete_project(1, self.user)

        self.service.project_repo.delete.assert_called_once_with(project)
