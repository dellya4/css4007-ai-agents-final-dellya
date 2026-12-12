from copy import deepcopy


class SessionMemory:
    """
    Stores conversation history during one CLI session.

    The history includes:
    - User messages
    - Assistant responses
    - Tool calls
    - Tool results
    """

    def __init__(self):
        self.history = []

    def add_user_message(self, message: str):
        self.history.append({
            "role": "user",
            "content": message
        })

    def add_assistant_message(self, message: str):
        self.history.append({
            "role": "assistant",
            "content": message
        })

    def add_tool_items(self, items: list):
        self.history.extend(deepcopy(items))

    def get_history(self):
        return deepcopy(self.history)

    def reset(self):
        self.history.clear()

    def is_empty(self):
        return len(self.history) == 0