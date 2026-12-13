from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

import convoke.tasks.service as service_module
from convoke.tasks.models import Priority, Status, TaskIn, TaskNotFound
from convoke.tasks.service import TaskService
from convoke.tasks.store import InMemoryTaskStore

NOW = datetime(2026, 12, 1, 9, 0, 0)

MON = date(2026, 12, 7)
FRI = date(2026, 12, 11)


class FakeClock:
    def __init__(self, now: datetime):
        self.now = now

    def __call__(self) -> datetime:
        return self.now


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock(NOW)


@pytest.fixture
def service(clock) -> TaskService:
    return TaskService(InMemoryTaskStore(), now=clock)


def titles(tasks) -> list[str]:
    return [task.title for task in tasks]


def test_create_sets_defaults(service):
    task = service.create(task_in=TaskIn(title="Drink Water"))

    assert task.id == 1
    assert task.status == Status.OPEN
    assert task.priority == Priority.NORMAL
    assert task.created_at == NOW
    assert task.completed_at is None


def test_list_sorts_soonest_due_first_no_due_last(service):
    service.create(TaskIn(title="Friday", due=FRI))
    service.create(TaskIn(title="No due"))
    service.create(TaskIn(title="Monday", due=MON))

    assert titles(service.list()) == ["Monday", "Friday", "No due"]


def test_list_ties_ordered_by_id(service):
    first = service.create(TaskIn(title="B", due=MON))
    second = service.create(TaskIn(title="A", due=MON))

    assert [task.id for task in service.list()] == [first.id, second.id]


def test_list_no_filters_returns_all(service):
    for n in range(3):
        service.create(TaskIn(title=f"task {n}"))

    assert len(service.list()) == 3


def test_list_filter_by_status(service):
    service.create(TaskIn(title="Open"))
    done = service.create(TaskIn(title="Done"))
    service.complete(done.id)

    assert titles(service.list(status=Status.DONE)) == ["Done"]


def test_list_filter_by_tag(service):
    service.create(TaskIn(title="Home", tags=["home"]))
    service.create(TaskIn(title="Work", tags=["work"]))

    assert titles(service.list(tag="home")) == ["Home"]


def test_list_filter_by_due_before(service):
    service.create(TaskIn(title="1 Dec", due=date(2026, 12, 1)))
    service.create(TaskIn(title="10 Dec", due=date(2026, 12, 10)))
    service.create(TaskIn(title="No due"))

    assert titles(service.list(due_before=date(2026, 12, 5))) == ["1 Dec"]


def test_list_due_before_is_strict(service):
    service.create(TaskIn(title="On the day", due=date(2026, 12, 5)))

    assert service.list(due_before=date(2026, 12, 5)) == []


def test_list_filters_combine(service):
    service.create(TaskIn(title="Open home", tags=["home"]))
    done_home = service.create(TaskIn(title="Done home", tags=["home"]))
    service.create(TaskIn(title="Open work", tags=["work"]))
    service.complete(done_home.id)

    assert titles(service.list(status=Status.OPEN, tag="home")) == ["Open home"]


def test_complete_marks_done(service):
    task = service.create(TaskIn(title="Drink Water"))

    done = service.complete(task.id)

    assert done.status == Status.DONE
    assert done.completed_at == NOW
    assert service.get(task.id) == done


def test_complete_twice_is_unchanged(service, clock):
    task = service.create(TaskIn(title="Drink Water"))
    first = service.complete(task.id)

    clock.now += timedelta(hours=1)
    second = service.complete(task.id)

    assert second == first
    assert second.completed_at == NOW


@pytest.mark.parametrize("method", ["get", "complete", "delete"])
def test_unknown_id_raises(service, method):
    with pytest.raises(TaskNotFound):
        getattr(service, method)(99)


def test_delete_then_get_raises(service):
    task = service.create(TaskIn(title="Drink Water"))

    service.delete(task.id)

    with pytest.raises(TaskNotFound):
        service.get(task.id)


def test_service_has_no_fastapi_import():
    source = Path(service_module.__file__).read_text()

    assert "fastapi" not in source
