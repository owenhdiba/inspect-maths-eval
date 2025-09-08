import re  # noqa: D100
from dataclasses import dataclass

import pytest
from inspect_ai.scorer import CORRECT, INCORRECT, Target
from utils import simple_task_state

from inspect_maths_eval.scoring import (
    agent_expression_scorer,
    create_pattern,
    expression_scorer,
    parse_expression,
)


@dataclass
class PatternTestCase:
    allowed_numbers: set[int]
    example_expression: str


@dataclass
class SolutionTestCase:
    allowed_numbers: set[int]
    model_output: str
    target_number: int
    score: str


@pytest.mark.parametrize(
    "test_case",
    [
        PatternTestCase({1, 2, 3}, "1*2*3"),
        PatternTestCase({1, 5, -1}, "5*1+-1"),
    ],
)
def test_create_pattern(test_case):
    p = create_pattern(test_case.allowed_numbers)
    print(p)
    assert re.fullmatch(p, test_case.example_expression)


def test_parse_output():
    pattern = r"1\+2\+3"
    assert parse_expression(pattern, "1+2+3")


@pytest.mark.parametrize(
    "test_case",
    [
        SolutionTestCase(
            allowed_numbers={4, 5, 6},
            model_output="ANSWER:4 + 5 + 6",
            target_number=15,
            score=CORRECT,
        ),
        SolutionTestCase(
            allowed_numbers={4, 5, 6},
            model_output="answer:4 + 5 + 6",
            target_number=15,
            score=CORRECT,
        ),
        SolutionTestCase(
            allowed_numbers={4, 5, 6},
            model_output="4 + 5 + 6",
            target_number=15,
            score=INCORRECT,
        ),
        SolutionTestCase(
            allowed_numbers={-1, 2, 3},
            model_output="ANSWER:-1 * 2 + 3 * 2",
            target_number=4,
            score=CORRECT,
        ),
    ],
)
@pytest.mark.anyio
async def test_scoring(test_case):
    scorer = expression_scorer()
    state = simple_task_state(
        model_output=test_case.model_output,
        metadata={
            "target_number": test_case.target_number,
            "allowed_numbers": test_case.allowed_numbers,
        },
    )
    result = await scorer(state=state, target=Target(""))
    print(result.explanation)
    assert result.text == test_case.score


@pytest.mark.parametrize(
    "test_case",
    [
        SolutionTestCase(
            allowed_numbers={4, 5, 6},
            model_output="4 + 5 + 6",
            target_number=15,
            score=CORRECT,
        ),
        SolutionTestCase(
            allowed_numbers={-1, 2, 3},
            model_output="-1 * 2 + 3 * 2",
            target_number=4,
            score=CORRECT,
        ),
    ],
)
@pytest.mark.anyio
async def test_agent_scoring(test_case):
    scorer = agent_expression_scorer()
    state = simple_task_state(
        model_output=test_case.model_output,
        metadata={
            "target_number": test_case.target_number,
            "allowed_numbers": test_case.allowed_numbers,
        },
    )
    result = await scorer(state=state, target=Target(""))
    print(result.explanation)
    assert result.text == test_case.score
