from enum import Enum
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator


class Kind(str, Enum):
    WITHDRAW = "withdrawal_requested"
    REVIEW_REQUEST = "review_requested"
    REVIEW_CLEAR = "review_confirmed"
    RUNNER_RETURN = "runner_return_confirmed"
    BURRO_RETURN = "burro_return_confirmed"
    TRANSPORT_PROPOSE = "transport_proposed"
    TRANSPORT_APPROVE = "transport_approved"
    CHECKPOINT = "checkpoint_report"


class Event(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    event_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    team_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    subject_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    kind: Kind
    source: Literal["runner", "handler", "veterinarian", "checkpoint", "planner"]
    occurred_s: float = Field(ge=0, le=86400)
    received_s: float = Field(ge=0, le=86400)
    capacity: int | None = Field(default=None, ge=0, le=20)
    animals: tuple[str, ...] = ()

    @model_validator(mode="after")
    def valid_clock(self):
        if self.received_s < self.occurred_s:
            raise ValueError("Received time precedes occurrence")
        if len(set(self.animals)) != len(self.animals):
            raise ValueError("Animal manifest contains duplicate identities")
        return self


class Scenario(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    scenario_id: str
    title: str
    simulated: Literal[True] = True
    seed: int
    team_id: str = "team-1407"
    runner_id: str = "runner-1407"
    burro_id: str = "burro-miles-fictional"
    companion_id: str | None = "burro-pip-fictional"
    companion_required: bool = True
    review_required: bool = True
    transport_required: bool = True
    events: tuple[Event, ...]


class State(BaseModel):
    runner_returned: bool = False
    burro_returned: bool = False
    review_cleared: bool = False
    transport_approved: bool = False
    withdrawal_requested: bool = False
    rejected_events: int = 0
    duplicate_events: int = 0
    accepted_events: int = 0
    blocked_reasons: list[str] = Field(default_factory=list)
    status: Literal["OPEN", "RESOLVED"] = "OPEN"


class Candidate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(max_length=140)
    failure_kind: Literal["missing_burro_handoff", "late_report", "wrong_identity", "capacity_conflict", "companion_conflict"]
    explanation: str = Field(max_length=1400)
    source_ids: list[str] = Field(min_length=1, max_length=4)
    human_review: Literal[True]
    simulated: Literal[True]


class Exploration(BaseModel):
    model_config = ConfigDict(extra="forbid")
    candidates: list[Candidate] = Field(min_length=1, max_length=5)
    uncertainty: str = Field(max_length=900)
