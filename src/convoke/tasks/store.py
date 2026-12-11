from datetime import datetime
from typing import Protocol

from convoke.tasks.models import Status, Task, TaskIn


class TaskStore(Protocol):
    def add(self, task_in: TaskIn, created_at: datetime) -> Task: ...
    def get(self, task_id: int) -> Task | None: ...
    def all(self) -> list[Task]: ...
    def save(self, task: Task) -> Task: ...
    def delete(self, task_id: int) -> bool: ...


class InMemoryTaskStore:
    def __init__(self) -> None:
        self.id = 1
        self.tasks: list[Task] = []

    def add(self, task_in: TaskIn, created_at: datetime) -> Task:
        task = Task(
            **task_in.model_dump(),
            id=self.id,
            status=Status.OPEN,
            created_at=created_at,
        )

        self.id += 1

        self.tasks.append(task)

        return task.model_copy(deep=True)

    def get(self, task_id: int) -> Task | None:
        value = next((task for task in self.tasks if task.id == task_id), None)
        return value.model_copy(deep=True) if value is not None else None

    def all(self) -> list[Task]:
        return [t.model_copy(deep=True) for t in self.tasks]

    def save(self, task: Task) -> Task:
        task_copy = task.model_copy(deep=True)
        self.tasks = [
            task_copy if task_copy.id == saved_task.id else saved_task
            for saved_task in self.tasks
        ]
        return task_copy.model_copy(deep=True)

    def delete(self, task_id: int) -> bool:
        prev_len = len(self.tasks)

        self.tasks = [task for task in self.tasks if task.id != task_id]

        return prev_len > len(self.tasks)
