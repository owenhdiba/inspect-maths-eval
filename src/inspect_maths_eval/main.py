# ruff: noqa: D103
from inspect_ai import Task, task  # noqa: D100
from inspect_ai.agent import agent, as_solver, react
from inspect_ai.dataset import csv_dataset
from inspect_ai.solver import generate, prompt_template, use_tools
from inspect_ai.tool import bash, python, tool

from inspect_maths_eval.config import DATASET_PATH, MAX_PROBLEMS, SANDBOX_DIR
from inspect_maths_eval.example_generation import Difficulty, record_to_sample
from inspect_maths_eval.prompts import (
    AGENT_PROMPT_TEMPLATE,
    FAST_PROMPT_TEMPLATE,
    PROMPT_TEMPLATE,
    SANDBOX_PROMPT_TEMPLATE,
)
from inspect_maths_eval.scoring import agent_expression_scorer, expression_scorer


@tool
def add():
    """A tool for adding two numbers."""

    async def execute(x: int, y: int):
        """Add two numbers.

        Args:
            x: First number to add.
            y: Second number to add.

        Returns:
            The sum of the two numbers.
        """
        return x + y

    return execute


@tool
def multiply():
    """A tool for multiplying two numbers."""

    async def execute(x: int, y: int):
        """Multiply two numbers.

        Args:
            x: First number to multiply.
            y: Second number to multiply.

        Returns:
            The product of the two numbers.
        """
        return x + y

    return execute


dataset = csv_dataset(str(DATASET_PATH), record_to_sample)
dataset = dataset.filter(
    lambda sample: sample.metadata is not None
    and sample.metadata.get("difficulty") == Difficulty.MEDIUM
)
dataset.shuffle()
if dataset is not None:
    dataset = dataset[:MAX_PROBLEMS]


@task
def solve():
    return Task(
        dataset=dataset,
        solver=[
            prompt_template(PROMPT_TEMPLATE),
            # use_tools(add(), multiply()),
            generate(),
        ],
        scorer=expression_scorer(),
    )


@task
def solve_nothink():
    return Task(
        dataset=dataset,
        solver=[
            prompt_template(FAST_PROMPT_TEMPLATE),
            # use_tools(add(), multiply()),
            generate(),
        ],
        scorer=expression_scorer(),
    )


@task
def solve_inspect_maths_eval():
    return Task(
        dataset=dataset,
        solver=[
            prompt_template(PROMPT_TEMPLATE),
            use_tools(add(), multiply()),
            generate(),
        ],
        scorer=expression_scorer(),
    )


@agent
def python_agent(attempts=3):
    """Python ReAct agent with access to bash and python."""
    return react(
        tools=[bash(timeout=180), python(timeout=180)],
        attempts=attempts,
    )


@task
def solve_with_sandbox():
    return Task(
        dataset=dataset,
        solver=[
            prompt_template(SANDBOX_PROMPT_TEMPLATE),
            use_tools([bash(timeout=180), python(timeout=180)]),
            generate(),
        ],
        scorer=agent_expression_scorer(),
        sandbox=("docker", str(SANDBOX_DIR / "compose-custom.yaml")),
    )


@task
def solve_with_agent_sandbox():
    return Task(
        dataset=dataset,
        solver=[prompt_template(AGENT_PROMPT_TEMPLATE), as_solver(python_agent())],
        scorer=agent_expression_scorer(),
        sandbox=("docker", str(SANDBOX_DIR / "compose-custom.yaml")),
    )


if __name__ == "__main__":
    [print(data) for data in dataset]
