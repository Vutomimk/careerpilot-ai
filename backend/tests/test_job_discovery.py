from app.api.routes import job_discovery as discovery_route
from app.schemas.job_discovery import (
    DiscoveredJob,
    JobDiscoverySearch,
    JobDiscoverySearchRead,
)
from fastapi.testclient import TestClient


def register_and_login(client: TestClient, email: str) -> dict[str, str]:
    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "CareerPilotTest123!",
            "full_name": "Discovery Test User",
        },
    )
    assert registration.status_code == 201

    login = client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": "CareerPilotTest123!"},
    )
    assert login.status_code == 200
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_job_discovery_requires_authentication(client: TestClient):
    response = client.post(
        "/api/v1/job-discovery/search",
        json={"query": "Python Developer"},
    )
    assert response.status_code == 401


def test_job_discovery_reports_unconfigured_provider(
    client: TestClient,
    monkeypatch,
):
    headers = register_and_login(client, "discovery-disabled@example.com")
    monkeypatch.setattr(discovery_route, "get_job_source", lambda: None)

    response = client.post(
        "/api/v1/job-discovery/search",
        headers=headers,
        json={"query": "Python Developer"},
    )

    assert response.status_code == 503
    assert "no approved vacancy provider" in response.json()["detail"]


def test_job_discovery_validates_search_query(client: TestClient):
    headers = register_and_login(client, "discovery-validation@example.com")
    response = client.post(
        "/api/v1/job-discovery/search",
        headers=headers,
        json={"query": "x"},
    )
    assert response.status_code == 422


def test_demo_catalogue_returns_sample_vacancies(client: TestClient):
    headers = register_and_login(client, "discovery-demo@example.com")

    response = client.post(
        "/api/v1/job-discovery/search",
        headers=headers,
        json={"query": "Python"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["provider"] == "CareerPilot Sample Catalogue"
    assert payload["results"]
    assert all(item["is_demo"] is True for item in payload["results"])
    assert all("SAMPLE VACANCY" in item["description"] for item in payload["results"])
    assert all(item["source_url"] is None for item in payload["results"])
    assert all(item["apply_url"] is None for item in payload["results"])


def test_job_discovery_returns_provider_results_when_adapter_is_available(
    client: TestClient,
    monkeypatch,
):
    headers = register_and_login(client, "discovery-provider@example.com")

    class FakeProvider:
        name = "Licensed Test Source"

        def search(self, request: JobDiscoverySearch) -> JobDiscoverySearchRead:
            assert request.query == "Python Developer"
            vacancy = DiscoveredJob(
                external_id="test-123",
                title="Python Developer",
                company="Example Ltd",
                location="Johannesburg",
                description="Build and maintain Python applications.",
                source_name=self.name,
                source_url="https://example.com/jobs/test-123",
                apply_url="https://example.com/apply/test-123",
            )
            return JobDiscoverySearchRead(
                provider=self.name,
                results=[vacancy],
                page=request.page,
                has_more=False,
            )

    monkeypatch.setattr(
        discovery_route,
        "get_job_source",
        lambda: FakeProvider(),
    )

    response = client.post(
        "/api/v1/job-discovery/search",
        headers=headers,
        json={"query": "Python Developer"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["provider"] == "Licensed Test Source"
    assert payload["results"][0]["external_id"] == "test-123"
    assert payload["results"][0]["apply_url"] == ("https://example.com/apply/test-123")


def test_user_can_save_demo_vacancy_and_application(
    client: TestClient,
    monkeypatch,
):
    headers = register_and_login(client, "discovery-save@example.com")
    monkeypatch.setattr(
        discovery_route,
        "get_job_source",
        lambda: object(),
    )

    response = client.post(
        "/api/v1/job-discovery/demo-python-developer/save",
        headers=headers,
    )

    assert response.status_code == 201
    job = response.json()
    assert job["title"] == "Junior Python Developer"
    assert job["currency"] == "ZAR"
    assert "SAMPLE VACANCY" in job["description"]

    applications = client.get(
        "/api/v1/applications",
        headers=headers,
    )

    assert applications.status_code == 200
    assert len(applications.json()) == 1
    application = applications.json()[0]
    assert application["job_id"] == job["id"]
    assert application["status"] == "Saved"
    assert application["source"] == "CareerPilot Sample Catalogue"
    assert "SAMPLE VACANCY" in application["notes"]


def test_saving_same_demo_vacancy_twice_returns_conflict(
    client: TestClient,
    monkeypatch,
):
    headers = register_and_login(client, "discovery-duplicate@example.com")
    monkeypatch.setattr(
        discovery_route,
        "get_job_source",
        lambda: object(),
    )
    endpoint = "/api/v1/job-discovery/demo-python-developer/save"

    first = client.post(endpoint, headers=headers)
    second = client.post(endpoint, headers=headers)

    assert first.status_code == 201
    assert second.status_code == 409


def test_demo_vacancy_save_is_isolated_between_users(
    client: TestClient,
    monkeypatch,
):
    monkeypatch.setattr(
        discovery_route,
        "get_job_source",
        lambda: object(),
    )
    first_user = register_and_login(client, "discovery-owner@example.com")
    second_user = register_and_login(client, "discovery-other@example.com")
    endpoint = "/api/v1/job-discovery/demo-python-developer/save"

    saved = client.post(endpoint, headers=first_user)
    other_jobs = client.get("/api/v1/jobs", headers=second_user)
    other_applications = client.get(
        "/api/v1/applications",
        headers=second_user,
    )

    assert saved.status_code == 201
    assert other_jobs.status_code == 200
    assert other_jobs.json() == []
    assert other_applications.status_code == 200
    assert other_applications.json() == []


def test_saving_unknown_demo_vacancy_returns_not_found(
    client: TestClient,
    monkeypatch,
):
    headers = register_and_login(client, "discovery-missing@example.com")
    monkeypatch.setattr(
        discovery_route,
        "get_job_source",
        lambda: object(),
    )

    response = client.post(
        "/api/v1/job-discovery/unknown-vacancy/save",
        headers=headers,
    )

    assert response.status_code == 404
