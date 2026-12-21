from insurance.models import Policy
from insurance.repositories import PolicyRepository
from insurance.schemas import PolicyCreate


class PolicyService:
    def __init__(self, repository: PolicyRepository):
        self.repository = repository

    @staticmethod
    def calculate_premium(coverage_amount: float, year_built: int) -> float:
        base_rate = 0.005  # 0.5% base rate
        if year_built < 1990:
            base_rate += 0.002
        return round(coverage_amount * base_rate, 2)

    def issue_policy(self, data: PolicyCreate) -> Policy:
        home = self.repository.get_home(data.home_id)
        if not home:
            raise LookupError(f"Home {data.home_id} not found")

        if self.repository.get_active_policy_for_home(data.home_id):
            raise ValueError(f"Home {data.home_id} already has an active policy")

        premium = self.calculate_premium(data.coverage_amount, home.year_built)
        policy = Policy(
            home_id=data.home_id,
            coverage_amount=data.coverage_amount,
            premium=premium,
            status="ACTIVE",
        )
        return self.repository.create_policy(policy)

    def get_policy(self, policy_id: int) -> Policy:
        policy = self.repository.get_policy(policy_id)
        if not policy:
            raise LookupError(f"Policy {policy_id} not found")
        return policy

    def list_policies(self, status: str | None = None) -> list[Policy]:
        return self.repository.list_policies(status=status)

    def cancel_policy(self, policy_id: int) -> Policy:
        policy = self.get_policy(policy_id)
        if policy.status == "CANCELLED":
            raise ValueError(f"Policy {policy_id} is already cancelled")
        policy.status = "CANCELLED"
        return self.repository.update_policy(policy)