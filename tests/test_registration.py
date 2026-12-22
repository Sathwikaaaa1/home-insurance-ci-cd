import pytest 

def test_create_and_get_homeowner_and_home(flask_client):
    owner_res = flask_client.post(
        "/homeowners",
        json= {
            "name": "Asha",
            "email": "asha@example.com",
            "phone": "9876543210",
        }
    )
    assert owner_res.status_code == 201
    owner = owner_res.get_json()
    owner_id = owner["id"]

    home_res = flask_client.post(
        "/homes",
        json={
            "homeowner_id": owner_id,
            "address": "12 MG Road",
            "city": "Bengaluru",
            "year_built": 1985,
            "estimated_value": "5000000.00",
        }
    )
    assert home_res.status_code == 201

    get_res = flask_client.get(f"/homeowners/{owner_id}")
    assert get_res.status_code == 200
    data = get_res.get_json()
    assert data["name"] == "Asha"
    assert len(data["homes"]) == 1
    assert data["homes"][0]["address"] == "12 MG Road"

def test_duplicate_email_case_insensitive_returns_409(flask_client):
    first = flask_client.post(
        "/homeowners",
        json={
            "name": "Asha",
            "email": "asha@example.com",
            "phone": "9876543210",
        },
    )
    assert first.status_code == 201

    second = flask_client.post(
        "/homeowners",
        json={
            "name": "Asha Copy",
            "email": "ASHA@EXAMPLE.COM",
            "phone": "9123456780",
        },
    )
    assert second.status_code == 409

    all_owners = flask_client.get("/homeowners").get_json()
    assert len(all_owners) == 1

def test_create_home_for_missing_owner_returns_404(flask_client):
    res = flask_client.post(
        "/homes",
        json={
            "homeowner_id": 99999,
            "address": "1 Ghost St",
            "city": "Nowhere",
            "year_built": 2020,
            "estimated_value": "4000000.00",
        },
    )
    assert res.status_code == 404

@pytest.mark.parametrize("bad_value", ["0", "-1000", "500000.123"])
def test_home_invalid_estimated_value_returns_422(flask_client, bad_value):
    owner_id = flask_client.post(
        "/homeowners",
        json={
            "name": "Rohan",
            "email": "rohan@example.com",
            "phone": "9123456780",
        },
    ).get_json()["id"]

    res = flask_client.post(
        "/homes",
        json={
            "homeowner_id": owner_id,
            "address": "45 Anna Salai",
            "city": "Chennai",
            "year_built": 2018,
            "estimated_value": bad_value,
        },
    )
    assert res.status_code == 422