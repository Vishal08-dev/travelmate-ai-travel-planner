from decimal import Decimal
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, model_validator

from .common import SourceMetadata


class BudgetStatus(str, Enum):
    WITHIN_BUDGET = "WITHIN_BUDGET"
    OVER_BUDGET = "OVER_BUDGET"
    UNKNOWN = "UNKNOWN"


class RecommendationStatus(str, Enum):
    RECOMMENDATIONS_READY = "RECOMMENDATIONS_READY"
    INSUFFICIENT_DATA = "INSUFFICIENT_DATA"


class BudgetRecommendationOutput(BaseModel):
    """
    Structured output from the Budget Agent.

    This contains recommendations only.
    It does not contain trusted budget calculations.
    """

    status: RecommendationStatus

    recommended_accommodation: dict[str, Any] | None = None
    recommended_transport: dict[str, Any] | None = None

    alternative_accommodations: list[dict[str, Any]] = Field(
        default_factory=list
    )

    alternative_transport: list[dict[str, Any]] = Field(
        default_factory=list
    )

    recommendation_reasoning: str = ""
    missing_information: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class ExpenseItem(BaseModel):
    category: str
    description: str
    amount: Decimal | None = Field(default=None, ge=0)
    currency: str = "INR"
    source_metadata: SourceMetadata | None = None


class BudgetOutput(BaseModel):
    """
    Deterministic calculation result for a proposed expense set.
    """

    expenses: list[ExpenseItem] = Field(default_factory=list)

    total_cost: Decimal | None = Field(default=None, ge=0)
    maximum_budget: Decimal | None = Field(default=None, gt=0)
    remaining_budget: Decimal | None = None

    currency: str = "INR"
    status: BudgetStatus = BudgetStatus.UNKNOWN

    @model_validator(mode="after")
    def validate_totals(self):

        if self.status == BudgetStatus.UNKNOWN:
            return self

        if self.total_cost is None or self.maximum_budget is None:
            raise ValueError(
                "Known budget status requires total and maximum budget"
            )

        if any(item.amount is None for item in self.expenses):
            raise ValueError(
                "Known budget status cannot contain missing prices"
            )

        if any(
            item.currency.upper() != self.currency.upper()
            for item in self.expenses
        ):
            raise ValueError(
                "All expense currencies must match the budget currency"
            )

        expected_total = sum(
            (item.amount for item in self.expenses),
            Decimal("0")
        )

        if self.total_cost != expected_total:
            raise ValueError(
                "Total cost does not match expense amounts"
            )

        expected_status = (
            BudgetStatus.WITHIN_BUDGET
            if expected_total <= self.maximum_budget
            else BudgetStatus.OVER_BUDGET
        )

        if self.status != expected_status:
            raise ValueError(
                "Budget status does not match calculated values"
            )

        expected_remaining = self.maximum_budget - expected_total

        if self.remaining_budget != expected_remaining:
            raise ValueError(
                "Remaining budget does not match calculated values"
            )

        return self