from decimal import Decimal
import pytest


def _create_owner_and_home(
    flask_client,
    *,
    email: str = "asha@example.com",
    year_built: int = 2015,
    estimated_value: str = "5000000.00",
) -> tuple[int, int]:
    owner_id = flask_client.post(
        "/homeowners",
        json={"name": "Owner", "email": email, "phone": "9876543210"},
    ).get_json()["id"]
    home_id = flask_client.post(
        "/homes",
        json={
            "homeowner_id": owner_id,
            "address": "12 MG Road",
            "city": "Bengaluru",
            "year_built": year_built,
            "estimated_value": estimated_value,
        },
    ).get_json()["id"]
    return owner_id, home_id


@pytest.mark.parametrize(
    ("coverage_amount", "expected_premium"),
    [
        ("200000.00", "1000.00"),
        ("1500000.00", "4500.00"),
        ("1000005.00", "3000.02"),
    ],
)
def test_premium_calculation(
    flask_client,
    fastapi_client,
    coverage_amount,
    expected_premium,
):
    _, home_id = _create_owner_and_home(
        flask_client,
        estimated_value="5000000.00",
    )
    res = fastapi_client.post(
        "/policies",
        json={"home_id": home_id, "coverage_amount": coverage_amount},
    )
    assert res.status_code == 201
    assert Decimal(str(res.json()["premium"])) == Decimal(expected_premium)

@pytest.mark.parametrize("bad_amount", ["0", "-500", "100000.123"])
def test_policy_invalid_coverage_amount_returns_422(
    flask_client, fastapi_client, bad_amount
):
    _, home_id = _create_owner_and_home(flask_client)
    res = fastapi_client.post(
        "/policies",
        json={"home_id": home_id, "coverage_amount": bad_amount},
    )
    assert res.status_code == 422


def test_coverage_boundary_above_fails_equal_succeeds(flask_client, fastapi_client):
    _, home_id = _create_owner_and_home(
        flask_client, estimated_value="4000000.00"
    )
    above = fastapi_client.post(
        "/policies",
        json={"home_id": home_id, "coverage_amount": "4000000.01"},
    )
    assert above.status_code == 409

    equal = fastapi_client.post(
        "/policies",
        json={"home_id": home_id, "coverage_amount": "4000000.00"},
    )
    assert equal.status_code == 201


def test_duplicate_active_policy_returns_409_and_keeps_original(
    flask_client, fastapi_client
):
    _, home_id = _create_owner_and_home(flask_client)
    first = fastapi_client.post(
        "/policies",
        json={"home_id": home_id, "coverage_amount": "2000000.00"},
    )
    assert first.status_code == 201
    first_id = first.json()["id"]
    first_premium = first.json()["premium"]

    second = fastapi_client.post(
        "/policies",
        json={"home_id": home_id, "coverage_amount": "3000000.00"},
    )
    assert second.status_code == 409

    fetched = fastapi_client.get(f"/policies/{first_id}")
    assert fetched.status_code == 200
    assert fetched.json()["premium"] == first_premium


def test_cancel_policy_twice_and_reissue_keeps_old_row(
    flask_client, fastapi_client
):
    _, home_id = _create_owner_and_home(flask_client)
    first_id = fastapi_client.post(
        "/policies",
        json={"home_id": home_id, "coverage_amount": "2000000.00"},
    ).json()["id"]

    cancel_1 = fastapi_client.post(f"/policies/{first_id}/cancel")
    assert cancel_1.status_code == 200
    assert cancel_1.json()["status"] == "CANCELLED"

    cancel_2 = fastapi_client.post(f"/policies/{first_id}/cancel")
    assert cancel_2.status_code == 409

    replacement = fastapi_client.post(
        "/policies",
        json={"home_id": home_id, "coverage_amount": "2500000.00"},
    )
    assert replacement.status_code == 201
    assert replacement.json()["status"] == "ACTIVE"

    all_policies = fastapi_client.get("/policies").json()
    assert len(all_policies) == 2
    statuses = {p["id"]: p["status"] for p in all_policies}
    assert statuses[first_id] == "CANCELLED"
    assert statuses[replacement.json()["id"]] == "ACTIVE"


def test_filter_policies_by_status(flask_client, fastapi_client):
    _, home_1 = _create_owner_and_home(flask_client, email="a@example.com")
    _, home_2 = _create_owner_and_home(flask_client, email="b@example.com")

    p1 = fastapi_client.post(
        "/policies", json={"home_id": home_1, "coverage_amount": "1000000.00"}
    ).json()["id"]
    p2 = fastapi_client.post(
        "/policies", json={"home_id": home_2, "coverage_amount": "1500000.00"}
    ).json()["id"]

    fastapi_client.post(f"/policies/{p1}/cancel")

    active = fastapi_client.get("/policies?status=ACTIVE").json()
    cancelled = fastapi_client.get("/policies?status=CANCELLED").json()

    assert [p["id"] for p in active] == [p2]
    assert [p["id"] for p in cancelled] == [p1]