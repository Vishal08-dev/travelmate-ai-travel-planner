from enum import Enum

from pydantic import BaseModel, Field, model_validator

from app.schemas.planner import SpecialistAgent


class JudgeDecision(BaseModel):
    approved: bool

    agents_to_rerun: list[SpecialistAgent] = Field(
        default_factory=list
    )

    issues: list[str] = Field(default_factory=list)

    missing_information: list[str] = Field(
        default_factory=list
    )

    needs_user_input: bool = False

    reasoning: str

    @model_validator(mode="after")
    def validate_decision(self):
        if len(self.agents_to_rerun) != len(set(self.agents_to_rerun)):
            raise ValueError("An agent cannot be listed more than once.")

        if self.approved and self.agents_to_rerun:
            raise ValueError(
                "An approved result cannot request agent reruns."
            )

        if not self.approved and not (
            self.agents_to_rerun or self.needs_user_input
        ):
            raise ValueError(
                "A rejected result must request a rerun or user input."
            )

        return self