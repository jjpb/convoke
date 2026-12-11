from datetime import datetime

import pytest

from convoke.tasks.models import Status, TaskIn
from convoke.tasks.store import InMemoryTaskStore

CREATED_AT = datetime(2026, 1, 1, 9, 0, 0)


@pytest.fixture
def store() -> InMemoryTaskStore:
    return InMemoryTaskStore()


def add_task(store: InMemoryTaskStore, title: str = "Buy milk"):
    return store.add(TaskIn(title=title), CREATED_AT)


def test_first_id(store):
    task = add_task(store)

    assert task.id == 1
    assert task.status == Status.OPEN
    assert task.completed_at is None
    assert task.created_at == CREATED_AT


def test_ids_increase(store):
    ids = [add_task(store, f"task {n}").id for n in range(3)]

    assert ids == [1, 2, 3]


def test_ids_not_reused(store):
    for n in range(3):
        add_task(store, f"task {n}")
    store.delete(3)

    task = add_task(store, "task 4")

    assert task.id == 4


def test_get(store):
    task = add_task(store)

    assert store.get(task.id) == task


def test_get_unknown(store):
    assert store.get(99) is None


def test_all(store):
    add_task(store, "a")
    add_task(store, "b")

    assert len(store.all()) == 2


def test_save(store):
    task = add_task(store, "old")
    copy = task.model_copy()
    copy.title = "new"

    store.save(copy)

    assert store.get(task.id).title == "new"


def test_no_hidden_changes(store):
    task = add_task(store, "old")

    task.title = "new"

    assert store.get(task.id).title == "old"


def test_delete(store):
    task = add_task(store)

    assert store.delete(task.id) is True
    assert store.get(task.id) is None


def test_delete_unknown(store):
    assert store.delete(99) is False


def test_separate_stores():
    store_a = InMemoryTaskStore()
    store_b = InMemoryTaskStore()

    add_task(store_a)

    assert store_b.all() == []
