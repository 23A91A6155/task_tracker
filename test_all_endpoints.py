"""
Full API endpoint test script - runs all endpoints from the video demo.
"""
import json
import urllib.request
import urllib.error

BASE = "http://localhost:8000"
TOKEN = None
HACKER_TOKEN = None
PROJECT_ID = None
TASK1_ID = None
TASK2_ID = None
TASK3_ID = None


def api(method, path, body=None, token=None):
    url = BASE + path
    data = json.dumps(body).encode() if body else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            status = resp.status
            try:
                result = json.loads(resp.read().decode())
            except:
                result = None
            return status, result
    except urllib.error.HTTPError as e:
        try:
            result = json.loads(e.read().decode())
        except:
            result = {"detail": str(e)}
        return e.code, result


def test(label, method, path, body=None, token=None, expect_status=200):
    status, result = api(method, path, body, token)
    icon = "✅" if status == expect_status else "❌"
    print(f"{icon} [{status}] {label}")
    if result:
        print(f"   → {json.dumps(result, indent=None)}")
    return status, result


print("=" * 60)
print("🚀 PROJECT MANAGEMENT API - FULL ENDPOINT TEST")
print("=" * 60)

# 1. Health
print("\n--- HEALTH CHECK ---")
test("Health Check", "GET", "/health")

# 2. Register
print("\n--- AUTHENTICATION ---")
test("Register user", "POST", "/api/auth/register",
     {"email": "demo@example.com", "password": "mypassword123"}, expect_status=201)

# 3. Duplicate register
test("Duplicate email (should fail)", "POST", "/api/auth/register",
     {"email": "demo@example.com", "password": "anotherpass"}, expect_status=400)

# 4. Login
_, result = test("Login", "POST", "/api/auth/login",
                 {"email": "demo@example.com", "password": "mypassword123"})
TOKEN = result["access_token"]
print(f"   🔑 Token: {TOKEN[:30]}...")

# 5. Wrong password
test("Wrong password (should fail)", "POST", "/api/auth/login",
     {"email": "demo@example.com", "password": "wrongpassword"}, expect_status=401)

# 6. Get profile
test("Get my profile", "GET", "/api/users/me", token=TOKEN)

# 7. No token
test("No token (should fail)", "GET", "/api/users/me", expect_status=401)

# 8. Create project
print("\n--- PROJECTS ---")
_, result = test("Create project", "POST", "/api/projects",
                 {"name": "My Demo Project", "description": "A project for the video demo"},
                 token=TOKEN, expect_status=201)
PROJECT_ID = result["id"]

# 9. List projects
test("List my projects", "GET", "/api/projects", token=TOKEN)

# 10. Pagination
test("List with pagination", "GET", "/api/projects?skip=0&limit=1", token=TOKEN)

# 11. Get project
test("Get single project", "GET", f"/api/projects/{PROJECT_ID}", token=TOKEN)

# 12. Update project
test("Update project", "PUT", f"/api/projects/{PROJECT_ID}",
     {"name": "Updated Project Name", "description": "Updated description"},
     token=TOKEN)

# 13-15. Create tasks
print("\n--- TASKS ---")
_, result = test("Create task 1 (DONE)", "POST", f"/api/projects/{PROJECT_ID}/tasks",
                 {"title": "Design database schema", "description": "Create ERD and models", "status": "DONE"},
                 token=TOKEN, expect_status=201)
TASK1_ID = result["id"]

_, result = test("Create task 2 (IN_PROGRESS)", "POST", f"/api/projects/{PROJECT_ID}/tasks",
                 {"title": "Implement API endpoints", "description": "Build all REST endpoints", "status": "IN_PROGRESS"},
                 token=TOKEN, expect_status=201)
TASK2_ID = result["id"]

_, result = test("Create task 3 (TODO)", "POST", f"/api/projects/{PROJECT_ID}/tasks",
                 {"title": "Write documentation", "description": "Create README and API docs", "status": "TODO"},
                 token=TOKEN, expect_status=201)
TASK3_ID = result["id"]

# 16. List tasks
test("List tasks for project", "GET", f"/api/projects/{PROJECT_ID}/tasks", token=TOKEN)

# 17. Get single task
test("Get single task", "GET", f"/api/tasks/{TASK1_ID}", token=TOKEN)

# 18. Update task
test("Update task status to DONE", "PUT", f"/api/tasks/{TASK2_ID}",
     {"title": "Implement API endpoints", "description": "All endpoints completed!", "status": "DONE"},
     token=TOKEN)

# 19. Delete task
test("Delete task", "DELETE", f"/api/tasks/{TASK3_ID}", token=TOKEN, expect_status=204)

# 20. Authorization test
print("\n--- AUTHORIZATION ---")
test("Register hacker", "POST", "/api/auth/register",
     {"email": "hacker@example.com", "password": "hackpass"}, expect_status=201)

_, result = test("Login hacker", "POST", "/api/auth/login",
                 {"email": "hacker@example.com", "password": "hackpass"})
HACKER_TOKEN = result["access_token"]

test("Hacker access project (should be 403)", "GET", f"/api/projects/{PROJECT_ID}",
     token=HACKER_TOKEN, expect_status=403)

# 21. Cascade delete
print("\n--- CASCADE DELETE ---")
test("Delete project (cascades tasks)", "DELETE", f"/api/projects/{PROJECT_ID}",
     token=TOKEN, expect_status=204)

test("Task gone after cascade (should be 404)", "GET", f"/api/tasks/{TASK1_ID}",
     token=TOKEN, expect_status=404)

print("\n" + "=" * 60)
print("🎉 ALL ENDPOINT TESTS COMPLETE!")
print("=" * 60)
