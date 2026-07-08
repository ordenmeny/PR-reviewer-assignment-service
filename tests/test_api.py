from httpx import AsyncClient


async def add_team(client: AsyncClient, members: list[dict]) -> None:
    response = await client.post(
        "/team/add",
        json={"team_name": "backend", "members": members},
    )
    assert response.status_code == 201, response.text


def member(user_id: str, active: bool = True) -> dict:
    return {"user_id": user_id, "username": user_id.upper(), "is_active": active}


async def test_team_create_get_and_duplicate(client: AsyncClient) -> None:
    await add_team(client, [member("u1"), member("u2")])

    get_response = await client.get("/team/get", params={"team_name": "backend"})
    assert get_response.status_code == 200
    assert get_response.json() == {
        "team_name": "backend",
        "members": [
            {"user_id": "u1", "username": "U1", "is_active": True},
            {"user_id": "u2", "username": "U2", "is_active": True},
        ],
    }

    duplicate_response = await client.post(
        "/team/add",
        json={"team_name": "backend", "members": []},
    )
    assert duplicate_response.status_code == 400
    assert duplicate_response.json()["error"]["code"] == "TEAM_EXISTS"


async def test_set_is_active_and_not_found(client: AsyncClient) -> None:
    await add_team(client, [member("u1")])

    response = await client.post("/users/setIsActive", json={"user_id": "u1", "is_active": False})
    assert response.status_code == 200
    assert response.json()["user"]["is_active"] is False

    missing_response = await client.post(
        "/users/setIsActive",
        json={"user_id": "missing", "is_active": True},
    )
    assert missing_response.status_code == 404
    assert missing_response.json()["error"]["code"] == "NOT_FOUND"


async def test_create_pr_assigns_up_to_two_active_reviewers(client: AsyncClient) -> None:
    await add_team(client, [member("u1"), member("u2"), member("u3"), member("u4", active=False)])

    response = await client.post(
        "/pullRequest/create",
        json={"pull_request_id": "pr-1", "pull_request_name": "Feature", "author_id": "u1"},
    )

    assert response.status_code == 201
    assert response.json()["pr"]["assigned_reviewers"] == ["u2", "u3"]
    assert response.json()["pr"]["status"] == "OPEN"
    assert "createdAt" in response.json()["pr"]


async def test_create_pr_with_zero_and_one_reviewer(client: AsyncClient) -> None:
    await add_team(client, [member("u1"), member("u2", active=False)])
    zero_response = await client.post(
        "/pullRequest/create",
        json={"pull_request_id": "pr-0", "pull_request_name": "Solo", "author_id": "u1"},
    )
    assert zero_response.status_code == 201
    assert zero_response.json()["pr"]["assigned_reviewers"] == []

    add_frontend_response = await client.post(
        "/team/add",
        json={"team_name": "frontend", "members": [member("u3"), member("u4")]},
    )
    assert add_frontend_response.status_code == 201
    one_response = await client.post(
        "/pullRequest/create",
        json={"pull_request_id": "pr-1", "pull_request_name": "One", "author_id": "u3"},
    )
    assert one_response.status_code == 201
    assert one_response.json()["pr"]["assigned_reviewers"] == ["u4"]


async def test_duplicate_pr_returns_pr_exists(client: AsyncClient) -> None:
    await add_team(client, [member("u1"), member("u2")])
    payload = {"pull_request_id": "pr-1", "pull_request_name": "Feature", "author_id": "u1"}

    assert (await client.post("/pullRequest/create", json=payload)).status_code == 201
    duplicate_response = await client.post("/pullRequest/create", json=payload)

    assert duplicate_response.status_code == 409
    assert duplicate_response.json()["error"]["code"] == "PR_EXISTS"


async def test_merge_is_idempotent(client: AsyncClient) -> None:
    await add_team(client, [member("u1"), member("u2")])
    await client.post(
        "/pullRequest/create",
        json={"pull_request_id": "pr-1", "pull_request_name": "Feature", "author_id": "u1"},
    )

    first_response = await client.post("/pullRequest/merge", json={"pull_request_id": "pr-1"})
    second_response = await client.post("/pullRequest/merge", json={"pull_request_id": "pr-1"})

    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert second_response.json()["pr"]["status"] == "MERGED"
    assert second_response.json()["pr"]["assigned_reviewers"] == ["u2"]


async def test_reassign_success_and_get_review(client: AsyncClient) -> None:
    await add_team(client, [member("u1"), member("u2"), member("u3"), member("u4")])
    await client.post(
        "/pullRequest/create",
        json={"pull_request_id": "pr-1", "pull_request_name": "Feature", "author_id": "u1"},
    )

    response = await client.post(
        "/pullRequest/reassign",
        json={"pull_request_id": "pr-1", "old_user_id": "u2"},
    )
    assert response.status_code == 200
    assert response.json()["replaced_by"] == "u4"
    assert response.json()["pr"]["assigned_reviewers"] == ["u3", "u4"]

    review_response = await client.get("/users/getReview", params={"user_id": "u4"})
    assert review_response.status_code == 200
    assert review_response.json()["pull_requests"] == [
        {
            "pull_request_id": "pr-1",
            "pull_request_name": "Feature",
            "author_id": "u1",
            "status": "OPEN",
        }
    ]


async def test_reassign_errors(client: AsyncClient) -> None:
    await add_team(client, [member("u1"), member("u2"), member("u3")])
    await client.post(
        "/pullRequest/create",
        json={"pull_request_id": "pr-1", "pull_request_name": "Feature", "author_id": "u1"},
    )

    not_assigned_response = await client.post(
        "/pullRequest/reassign",
        json={"pull_request_id": "pr-1", "old_user_id": "u1"},
    )
    assert not_assigned_response.status_code == 409
    assert not_assigned_response.json()["error"]["code"] == "NOT_ASSIGNED"

    no_candidate_response = await client.post(
        "/pullRequest/reassign",
        json={"pull_request_id": "pr-1", "old_user_id": "u2"},
    )
    assert no_candidate_response.status_code == 409
    assert no_candidate_response.json()["error"]["code"] == "NO_CANDIDATE"

    await client.post("/pullRequest/merge", json={"pull_request_id": "pr-1"})
    merged_response = await client.post(
        "/pullRequest/reassign",
        json={"pull_request_id": "pr-1", "old_user_id": "u2"},
    )
    assert merged_response.status_code == 409
    assert merged_response.json()["error"]["code"] == "PR_MERGED"


async def test_get_review_unknown_user_returns_not_found(client: AsyncClient) -> None:
    response = await client.get("/users/getReview", params={"user_id": "missing"})

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


async def test_assignments_stats_empty(client: AsyncClient) -> None:
    response = await client.get("/stats/assignments")

    assert response.status_code == 200
    assert response.json() == {"by_user": [], "by_pull_request": []}


async def test_assignments_stats_after_pr_create(client: AsyncClient) -> None:
    await add_team(client, [member("u1"), member("u2"), member("u3")])
    await client.post(
        "/pullRequest/create",
        json={"pull_request_id": "pr-1", "pull_request_name": "Feature", "author_id": "u1"},
    )

    response = await client.get("/stats/assignments")

    assert response.status_code == 200
    assert response.json() == {
        "by_user": [
            {"user_id": "u2", "username": "U2", "assignments_count": 1},
            {"user_id": "u3", "username": "U3", "assignments_count": 1},
        ],
        "by_pull_request": [
            {
                "pull_request_id": "pr-1",
                "pull_request_name": "Feature",
                "assignments_count": 2,
            }
        ],
    }


async def test_assignments_stats_after_reassign_reflects_current_state(
    client: AsyncClient,
) -> None:
    await add_team(client, [member("u1"), member("u2"), member("u3"), member("u4")])
    await client.post(
        "/pullRequest/create",
        json={"pull_request_id": "pr-1", "pull_request_name": "Feature", "author_id": "u1"},
    )
    await client.post(
        "/pullRequest/reassign",
        json={"pull_request_id": "pr-1", "old_user_id": "u2"},
    )

    response = await client.get("/stats/assignments")

    assert response.status_code == 200
    assert response.json() == {
        "by_user": [
            {"user_id": "u3", "username": "U3", "assignments_count": 1},
            {"user_id": "u4", "username": "U4", "assignments_count": 1},
        ],
        "by_pull_request": [
            {
                "pull_request_id": "pr-1",
                "pull_request_name": "Feature",
                "assignments_count": 2,
            }
        ],
    }


async def test_assignments_stats_after_merge_keeps_assignments(client: AsyncClient) -> None:
    await add_team(client, [member("u1"), member("u2"), member("u3")])
    await client.post(
        "/pullRequest/create",
        json={"pull_request_id": "pr-1", "pull_request_name": "Feature", "author_id": "u1"},
    )
    before_merge_response = await client.get("/stats/assignments")

    await client.post("/pullRequest/merge", json={"pull_request_id": "pr-1"})
    after_merge_response = await client.get("/stats/assignments")

    assert before_merge_response.status_code == 200
    assert after_merge_response.status_code == 200
    assert after_merge_response.json() == before_merge_response.json()
