from datetime import date, datetime
from enum import Enum
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints


class Priority(Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"


class Status(Enum):
    OPEN = "open"
    DONE = "done"


class TaskIn(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)] = (
        Field(description="Name for the task")
    )

    details: str | None = Field(default=None, description="Details for the task")
    due: date | None = Field(default=None, description="Due date for the task")
    priority: Priority = Field(default=Priority.NORMAL, description="Task Priority")
    tags: list[str] = Field(default=[], description="Array of tag for the task")


class Task(TaskIn):
    id: int = Field(description="ID for the task")
    status: Status = Field(description="Status for the task")
    created_at: datetime = Field(description="Date when task is created")
    completed_at: datetime | None = Field(
        default=None, description="Date when task is done"
    )


class TaskNotFound(Exception):
    pass
