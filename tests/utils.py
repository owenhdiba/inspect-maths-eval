from typing import Any  # noqa

from inspect_ai.model import ChatMessage, ModelName, ModelOutput
from inspect_ai.solver import TaskState


# Adapted from `https://github.com/UKGovernmentBEIS/inspect_ai/blob/main/tests/test_helpers/utils.py`
# The intention of this `simple_task_state` helper is to remove some of the
# boiler plate of creating a task for use in solver checks where we just need
# "some" state. Over time this will likely expand and need to be extracted into
# its own helper file with multiple options.
def simple_task_state(
    choices: list[str] = [],
    messages: list[ChatMessage] = [],
    model_output: str = "",
    metadata: dict[str, Any] = {},
) -> TaskState:
    return TaskState(
        choices=choices,
        epoch=0,
        input=[],
        messages=messages,
        model=ModelName(model="fake/model"),
        output=ModelOutput.from_content(model="model", content=model_output),
        sample_id=0,
        metadata=metadata,
    )
