from fastapi.testclient import TestClient


def register_and_login(client: TestClient, email: str) -> dict[str, str]:
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "CareerPilotTest123!",
            "full_name": "Application Test User",
        },
    )
    assert registration.status_code == 201

    login = client.post(
        "/api/v1/auth/login",
        data={
            "username": email,
            "password": "CareerPilotTest123!",
        },
    )
    assert login.status_code == 200

    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def create_job(client: TestClient, headers: dict[str, str]) -> dict:
    response = client.post(
        "/api/v1/jobs",
        headers=headers,
        json={
            "title": "Python Developer",
            "company": "Example Technology",
            "description": (
                "Develop and maintain backend applications, APIs and databases."
            ),
            "required_skills": ["Python", "SQL"],
        },
    )
    assert response.status_code == 201
    return response.json()


def create_application(
    client: TestClient,
    headers: dict[str, str],
    job_id: str,
) -> dict:
    response = client.post(
        "/api/v1/applications",
        headers=headers,
        json={
            "job_id": job_id,
            "source": "LinkedIn",
            "job_url": "https://example.com/jobs/123",
            "notes": "Prepare for the technical interview.",
        },
    )
    assert response.status_code == 201
    return response.json()


def test_application_crud_and_status_filter(client: TestClient):
    headers = register_and_login(client, "application-crud@example.com")
    job = create_job(client, headers)

    created = create_application(client, headers, job["id"])

    assert created["job_id"] == job["id"]
    assert created["status"] == "Saved"
    assert created["source"] == "LinkedIn"

    listing = client.get("/api/v1/applications", headers=headers)
    assert listing.status_code == 200
    assert len(listing.json()) == 1

    filtered = client.get(
        "/api/v1/applications",
        headers=headers,
        params={"status": "Applied"},
    )
    assert filtered.status_code == 200
    assert filtered.json() == []

    updated = client.patch(
        f"/api/v1/applications/{created['id']}",
        headers=headers,
        json={
            "status": "Applied",
            "notes": "Application submitted successfully.",
        },
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "Applied"
    assert updated.json()["notes"] == "Application submitted successfully."

    filtered = client.get(
        "/api/v1/applications",
        headers=headers,
        params={"status": "Applied"},
    )
    assert len(filtered.json()) == 1

    detail = client.get(
        f"/api/v1/applications/{created['id']}",
        headers=headers,
    )
    assert detail.status_code == 200

    deleted = client.delete(
        f"/api/v1/applications/{created['id']}",
        headers=headers,
    )
    assert deleted.status_code == 204

    missing = client.get(
        f"/api/v1/applications/{created['id']}",
        headers=headers,
    )
    assert missing.status_code == 404


def test_application_summary(client: TestClient):
    headers = register_and_login(client, "application-summary@example.com")

    first_job = create_job(client, headers)
    second_job = client.post(
        "/api/v1/jobs",
        headers=headers,
        json={
            "title": "Backend Developer",
            "company": "Another Company",
            "description": "Build and maintain backend software and services.",
            "required_skills": ["Python"],
        },
    ).json()

    first = create_application(client, headers, first_job["id"])
    second = create_application(client, headers, second_job["id"])

    client.patch(
        f"/api/v1/applications/{first['id']}",
        headers=headers,
        json={"status": "Interview"},
    )
    client.patch(
        f"/api/v1/applications/{second['id']}",
        headers=headers,
        json={"status": "Applied"},
    )

    response = client.get(
        "/api/v1/applications/summary",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["total"] == 2
    assert response.json()["by_status"]["Interview"] == 1
    assert response.json()["by_status"]["Applied"] == 1
    assert response.json()["by_status"]["Saved"] == 0


def test_application_requires_authentication(client: TestClient):
    response = client.get("/api/v1/applications")
    assert response.status_code == 401


def test_application_rejects_another_users_job(client: TestClient):
    owner_headers = register_and_login(
        client,
        "application-owner@example.com",
    )
    other_headers = register_and_login(
        client,
        "application-other@example.com",
    )

    job = create_job(client, owner_headers)

    response = client.post(
        "/api/v1/applications",
        headers=other_headers,
        json={"job_id": job["id"]},
    )

    assert response.status_code == 404


def test_application_records_are_private(client: TestClient):
    owner_headers = register_and_login(
        client,
        "application-private-owner@example.com",
    )
    other_headers = register_and_login(
        client,
        "application-private-other@example.com",
    )

    job = create_job(client, owner_headers)
    application = create_application(client, owner_headers, job["id"])

    listing = client.get(
        "/api/v1/applications",
        headers=other_headers,
    )
    assert listing.status_code == 200
    assert listing.json() == []

    detail = client.get(
        f"/api/v1/applications/{application['id']}",
        headers=other_headers,
    )
    assert detail.status_code == 404

    update = client.patch(
        f"/api/v1/applications/{application['id']}",
        headers=other_headers,
        json={"status": "Offer"},
    )
    assert update.status_code == 404

    delete = client.delete(
        f"/api/v1/applications/{application['id']}",
        headers=other_headers,
    )
    assert delete.status_code == 404


def test_application_prevents_duplicates(client: TestClient):
    headers = register_and_login(client, "application-duplicate@example.com")
    job = create_job(client, headers)

    create_application(client, headers, job["id"])

    duplicate = client.post(
        "/api/v1/applications",
        headers=headers,
        json={"job_id": job["id"]},
    )

    assert duplicate.status_code == 409


def test_application_rejects_invalid_status(client: TestClient):
    headers = register_and_login(client, "application-invalid@example.com")
    job = create_job(client, headers)

    invalid_create = client.post(
        "/api/v1/applications",
        headers=headers,
        json={
            "job_id": job["id"],
            "status": "Hired",
        },
    )
    assert invalid_create.status_code == 422

    application = create_application(client, headers, job["id"])

    invalid_update = client.patch(
        f"/api/v1/applications/{application['id']}",
        headers=headers,
        json={"status": "Hired"},
    )
    assert invalid_update.status_code == 422


def test_application_rejects_empty_update(client: TestClient):
    headers = register_and_login(client, "application-empty-update@example.com")
    job = create_job(client, headers)
    application = create_application(client, headers, job["id"])

    response = client.patch(
        f"/api/v1/applications/{application['id']}",
        headers=headers,
        json={},
    )

    assert response.status_code == 422
