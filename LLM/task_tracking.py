class TaskTracker:
    """
    Tracks the outcome of an agent execution.

    Supported statuses:
    - RUNNING
    - COMPLETED
    - FAILED
    - CANCELLED
    """

    CANCELLED_ERRORS = {
        "REPAIR_DECLINED",
        "CLONE_DECLINED",
        "USER_CANCELLED",
        "OPERATION_CANCELLED",
        "CONFIRMATION_DECLINED",
    }

    def __init__(self):
        self.status = "running"
        self.error_code = None
        self.tool_calls = 0

    def record_tool_result(self, result: dict):
        """
        Update task state using a tool result.
        """

        self.tool_calls += 1

        if not isinstance(result, dict):
            self.status = "failed"
            self.error_code = "INVALID_TOOL_RESULT"
            return

        error = result.get("error")

        if error is None:
            return

        error = str(error)

        if error in self.CANCELLED_ERRORS:
            self.status = "cancelled"
            self.error_code = error

        elif self.status != "cancelled":
            self.status = "failed"
            self.error_code = error

    def complete(self):
        """
        Mark the task completed if no failure
        or cancellation was recorded.
        """

        if self.status == "running":
            self.status = "completed"

        return self.status

    def fail(self, error_code: str):
        """
        Record an agent-level execution failure.
        """

        if self.status != "cancelled":
            self.status = "failed"
            self.error_code = error_code

    def get_status(self):
        return self.status

    def get_error_code(self):
        return self.error_code