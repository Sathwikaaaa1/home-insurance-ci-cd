from collections.abc import Generator

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from insurance.config import get_session_factory
from insurance.repositories import PolicyRepository
from insurance.schemas import PolicyCreate, PolicyDetail, PolicyRead
from insurance.services import PolicyService

router = APIRouter(prefix="/policies", tags=["policies"])

SessionLocal = get_session_factory() #gets mysql (teamdb)


def get_db_session() -> Generator[Session, None, None]:
    session = SessionLocal() 
    try:
        yield session
    finally:
        session.close()


def get_policy_service(
    session: Session = Depends(get_db_session), #depends is used to use the output of the function here, so it runs the inner function first
) -> PolicyService:
    return PolicyService(PolicyRepository(session))


def _to_policy_detail(policy) -> PolicyDetail:
    return PolicyDetail(
        id=policy.id,
        home_id=policy.home_id,
        coverage_amount=policy.coverage_amount,
        premium=policy.premium,
        status=policy.status,
        home_address=policy.home.address,
        owner_name=policy.home.homeowner.name,
    )


@router.post("", response_model=PolicyRead, status_code=status.HTTP_201_CREATED)
def issue_policy(
    payload: PolicyCreate,
    service: PolicyService = Depends(get_policy_service),
):
    try:
        return service.issue_policy(payload)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.get("", response_model=list[PolicyDetail])
def list_policies(
    status_filter: str | None = Query(default=None, alias="status"),
    service: PolicyService = Depends(get_policy_service),
):
    policies = service.list_policies(status=status_filter)
    return [_to_policy_detail(p) for p in policies]


@router.get("/{policy_id}", response_model=PolicyDetail)
def get_policy(
    policy_id: int,
    service: PolicyService = Depends(get_policy_service),
):
    try:
        policy = service.get_policy(policy_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return _to_policy_detail(policy)


@router.post("/{policy_id}/cancel", response_model=PolicyRead)
def cancel_policy(
    policy_id: int,
    service: PolicyService = Depends(get_policy_service),
):
    try:
        return service.cancel_policy(policy_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc