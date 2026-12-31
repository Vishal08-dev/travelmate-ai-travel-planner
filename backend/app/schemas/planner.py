from enum import Enum

from pydantic import BaseModel, Field, model_validator


class SpecialistAgent(str, Enum):
    TRANSPORT = "transport"
    ACCOMMODATION = "accommodation"
    RESEARCH = "research"
    BUDGET = "budget"
    ITINERARY = "itinerary"


class PlannerDecision(BaseModel):
    agents_to_run: list[SpecialistAgent] = Field(default_factory=list)

    execution_groups: list[list[SpecialistAgent]] = Field(
        default_factory=list
    )

    reasoning: str
    missing_information: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_execution_plan(self):
        selected = self.agents_to_run
        flattened = [
            agent
            for group in self.execution_groups
            for agent in group
        ]

        if len(selected) != len(set(selected)):
            raise ValueError("An agent cannot be selected more than once.")

        if any(not group for group in self.execution_groups):
            raise ValueError("Execution groups cannot be empty.")

        if len(flattened) != len(set(flattened)):
            raise ValueError("An agent cannot appear in multiple groups.")

        if set(selected) != set(flattened):
            raise ValueError(
                "Every selected agent must appear in exactly one execution group."
            )

        return self