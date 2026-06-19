def test_create_task(client, auth_headers, test_project):
    project_id = test_project["id"]
    response = client.post(
        f"/api/projects/{project_id}/tasks",
        json={"title": "My Task", "description": "A task", "status": "TODO"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "My Task"
    assert data["status"] == "TODO"
    assert data["project_id"] == project_id


def test_create_task_unauthenticated(client, test_project):
    project_id = test_project["id"]
    response = client.post(
        f"/api/projects/{project_id}/tasks",
        json={"title": "My Task", "description": "A task", "status": "TODO"},
    )
    assert response.status_code == 401


def test_list_tasks(client, auth_headers, test_project):
    project_id = test_project["id"]
    client.post(
        f"/api/projects/{project_id}/tasks",
        json={"title": "Task 1", "status": "TODO"},
        headers=auth_headers,
    )
    client.post(
        f"/api/projects/{project_id}/tasks",
        json={"title": "Task 2", "status": "IN_PROGRESS"},
        headers=auth_headers,
    )

    response = client.get(f"/api/projects/{project_id}/tasks", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_task(client, auth_headers, test_project):
    project_id = test_project["id"]
    create_resp = client.post(
        f"/api/projects/{project_id}/tasks",
        json={"title": "Fetch Me", "status": "TODO"},
        headers=auth_headers,
    )
    task_id = create_resp.json()["id"]

    response = client.get(f"/api/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Fetch Me"


def test_get_task_not_found(client, auth_headers):
    response = client.get("/api/tasks/99999", headers=auth_headers)
    assert response.status_code == 404


def test_update_task(client, auth_headers, test_project):
    project_id = test_project["id"]
    create_resp = client.post(
        f"/api/projects/{project_id}/tasks",
        json={"title": "Original", "status": "TODO"},
        headers=auth_headers,
    )
    task_id = create_resp.json()["id"]

    response = client.put(
        f"/api/tasks/{task_id}",
        json={"title": "Updated Task", "description": "Updated", "status": "DONE"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Task"
    assert data["status"] == "DONE"


def test_delete_task(client, auth_headers, test_project):
    project_id = test_project["id"]
    create_resp = client.post(
        f"/api/projects/{project_id}/tasks",
        json={"title": "Delete Me", "status": "TODO"},
        headers=auth_headers,
    )
    task_id = create_resp.json()["id"]

    response = client.delete(f"/api/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 204

    response = client.get(f"/api/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 404


def test_delete_project_cascades_tasks(client, auth_headers, test_project):
    project_id = test_project["id"]
    create_resp = client.post(
        f"/api/projects/{project_id}/tasks",
        json={"title": "Cascade Task", "status": "TODO"},
        headers=auth_headers,
    )
    task_id = create_resp.json()["id"]

    client.delete(f"/api/projects/{project_id}", headers=auth_headers)

    response = client.get(f"/api/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 404


def test_access_other_users_task(client, auth_headers, test_project):
    project_id = test_project["id"]
    create_resp = client.post(
        f"/api/projects/{project_id}/tasks",
        json={"title": "Private Task", "status": "TODO"},
        headers=auth_headers,
    )
    task_id = create_resp.json()["id"]

    client.post(
        "/api/auth/register",
        json={"email": "other2@example.com", "password": "otherpass"},
    )
    login_resp = client.post(
        "/api/auth/login",
        json={"email": "other2@example.com", "password": "otherpass"},
    )
    other_headers = {"Authorization": f"Bearer {login_resp.json()['access_token']}"}

    response = client.get(f"/api/tasks/{task_id}", headers=other_headers)
    assert response.status_code == 403
