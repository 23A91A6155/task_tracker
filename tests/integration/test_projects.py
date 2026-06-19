def test_create_project(client, auth_headers):
    response = client.post(
        "/api/projects",
        json={"name": "My Project", "description": "A project"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "My Project"
    assert data["description"] == "A project"
    assert "id" in data


def test_create_project_unauthenticated(client):
    response = client.post(
        "/api/projects",
        json={"name": "My Project", "description": "A project"},
    )
    assert response.status_code == 401


def test_list_projects(client, auth_headers, test_project):
    response = client.get("/api/projects", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1


def test_list_projects_pagination(client, auth_headers):
    for i in range(3):
        client.post(
            "/api/projects",
            json={"name": f"Project {i}", "description": f"Desc {i}"},
            headers=auth_headers,
        )
    response = client.get("/api/projects?skip=0&limit=2", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_project(client, auth_headers, test_project):
    project_id = test_project["id"]
    response = client.get(f"/api/projects/{project_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["id"] == project_id


def test_get_project_not_found(client, auth_headers):
    response = client.get("/api/projects/99999", headers=auth_headers)
    assert response.status_code == 404


def test_update_project(client, auth_headers, test_project):
    project_id = test_project["id"]
    response = client.put(
        f"/api/projects/{project_id}",
        json={"name": "Updated", "description": "Updated desc"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated"
    assert data["description"] == "Updated desc"


def test_delete_project(client, auth_headers, test_project):
    project_id = test_project["id"]
    response = client.delete(f"/api/projects/{project_id}", headers=auth_headers)
    assert response.status_code == 204

    response = client.get(f"/api/projects/{project_id}", headers=auth_headers)
    assert response.status_code == 404


def test_access_other_users_project(client, auth_headers, test_project):
    # Register and login as second user
    client.post(
        "/api/auth/register",
        json={"email": "other@example.com", "password": "otherpass"},
    )
    login_resp = client.post(
        "/api/auth/login",
        json={"email": "other@example.com", "password": "otherpass"},
    )
    other_headers = {"Authorization": f"Bearer {login_resp.json()['access_token']}"}

    project_id = test_project["id"]
    response = client.get(f"/api/projects/{project_id}", headers=other_headers)
    assert response.status_code == 403
