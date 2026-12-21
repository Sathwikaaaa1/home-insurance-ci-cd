from flask import Blueprint, g, jsonify, request
from pydantic import ValidationError

from insurance.schemas import (
    HomeCreate,
    HomeownerCreate,
    HomeownerRead,
    HomeownerSummary,
    HomeRead,
)

#to organize routes into a separate file instead of everything in flask_app.py
registration_bp = Blueprint("registration", __name__)


@registration_bp.post("/homeowners")
def create_homeowner():
    try:
        payload = HomeownerCreate.model_validate(request.get_json() or {})
    except ValidationError as exc:
        return jsonify({"message": "Invalid input", "details": exc.errors()}), 422

    #g is flask object - lives for one single HTTP request and gets thrown away when response is sent
    owner = g.registration_service.register_homeowner(payload)
    #jsonify - dict to HTTP json
    return jsonify(HomeownerRead.model_validate(owner).model_dump()), 201


@registration_bp.get("/homeowners")
def list_homeowners():
    owners = g.registration_service.list_homeowners()
    return jsonify([HomeownerRead.model_validate(o).model_dump() for o in owners])


@registration_bp.get("/homeowners/<int:homeowner_id>")
def get_homeowner(homeowner_id: int):
    owner = g.registration_service.get_owner_summary(homeowner_id)
    return jsonify(HomeownerSummary.model_validate(owner).model_dump())


@registration_bp.post("/homes")
def create_home():
    try:
        payload = HomeCreate.model_validate(request.get_json() or {})
    except ValidationError as exc:
        return jsonify({"message": "Invalid input", "details": exc.errors()}), 422

    home = g.registration_service.register_home(payload)
    return jsonify(HomeRead.model_validate(home).model_dump()), 201