from convoke.main import show_message


def test_hello():
    assert show_message() == "Word"
    assert show_message(word="Hello") == "Hello"
