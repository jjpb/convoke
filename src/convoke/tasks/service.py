from collections.abc import Callable
from datetime import UTC, date, datetime

from convoke.tasks.models import Status, Task, TaskIn, TaskNotFound
from convoke.tasks.store import TaskStore


class TaskService:
    def __init__(
        self, store: TaskStore, now: Callable[[], datetime] = lambda: datetime.now(UTC)
    ) -> None:
        self.now = now
        self.store = store

    def create(self, task_in: TaskIn) -> Task:
        return self.store.add(task_in=task_in, created_at=self.now())

    def get(self, task_id: int) -> Task:
        task = self.store.get(task_id=task_id)

        if task is None:
            raise TaskNotFound(task_id)

        return task

    def complete(self, task_id: int) -> Task:
        task = self.get(task_id=task_id)

        if task.status is Status.DONE:
            return task

        task.status = Status.DONE
        task.completed_at = self.now()

        return self.store.save(task=task)

    def list(
        self,
        status: Status | None = None,
        due_before: date | None = None,
        tag: str | None = None,
    ) -> list[Task]:
        tasks = self.store.all()

        if status is not None:
            tasks = [task for task in tasks if task.status == status]
        if due_before is not None:
            tasks = [
                task for task in tasks if task.due is not None and task.due < due_before
            ]
        if tag is not None:
            tasks = [task for task in tasks if tag in task.tags]

        return sorted(tasks, key=lambda t: (t.due is None, t.due or date.max, t.id))

    def delete(self, task_id: int) -> None:
        if not self.store.delete(task_id=task_id):
            raise TaskNotFound(task_id)
