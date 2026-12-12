from LLM.session_memory import SessionMemory


def test_memory_starts_empty():

    memory = SessionMemory()

    assert memory.is_empty() is True
    assert memory.get_history() == []


def test_user_message_saved():

    memory = SessionMemory()

    memory.add_user_message(
        "Show Office-Reference."
    )

    history = memory.get_history()

    assert len(history) == 1
    assert history[0]["role"] == "user"


def test_assistant_message_saved():

    memory = SessionMemory()

    memory.add_assistant_message(
        "The project contains three devices."
    )

    history = memory.get_history()

    assert history[0]["role"] == "assistant"


def test_conversation_order_preserved():

    memory = SessionMemory()

    memory.add_user_message("Show Office-Test.")

    memory.add_assistant_message(
        "Office-Test contains three nodes."
    )

    memory.add_user_message(
        "Compare it with the reference."
    )

    history = memory.get_history()

    assert len(history) == 3

    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"
    assert history[2]["role"] == "user"


def test_tool_results_saved():

    memory = SessionMemory()

    memory.add_tool_items([
        {
            "type": "function_call_output",
            "call_id": "call-001",
            "output": '{"match": true}'
        }
    ])

    history = memory.get_history()

    assert history[0]["type"] == "function_call_output"


def test_memory_reset():

    memory = SessionMemory()

    memory.add_user_message(
        "Show the topology."
    )

    memory.reset()

    assert memory.is_empty() is True


def test_history_copy_is_independent():

    memory = SessionMemory()

    memory.add_user_message("Hello.")

    history = memory.get_history()

    history[0]["content"] = "Modified"

    assert (
        memory.get_history()[0]["content"]
        == "Hello."
    )