import re  # noqa: D100

from asteval import Interpreter
from inspect_ai.scorer import (
    CORRECT,
    INCORRECT,
    AnswerPattern,
    Score,
    Target,
    accuracy,
    scorer,
    stderr,
)
from inspect_ai.solver import TaskState


def create_pattern(number_set: set[int]) -> str:
    """Create regex pattern from number set."""
    number_pattern = rf"({'|'.join([str(n) for n in number_set])})"
    expression_pattern = rf"({number_pattern}(\+|\*))*{number_pattern}"
    return expression_pattern


def parse_expression(pattern: str, solution: str) -> bool:
    """Checks if solution matches the target pattern."""
    return re.fullmatch(pattern, solution) is not None


def format_answer(input: str) -> str:
    """Incloses solution in quote marks so that it is rendered properly by the Inspect viewer."""
    return f"`{input}`"


def score_expression(state: TaskState, answer: str) -> Score:
    """Scores a math expression."""
    allowed_numbers = state.metadata.get("allowed_numbers")
    target_number = state.metadata.get("target_number")

    # Handle missing metadata keys
    if target_number is None or allowed_numbers is None:
        raise Exception

    pattern = create_pattern(allowed_numbers)
    # Check if the pattern is valid first. If not, return immediately.
    if not parse_expression(pattern, answer):
        return Score(
            value=INCORRECT,
            answer=format_answer(answer),
            explanation="Pattern not valid",
        )

    aeval = Interpreter()
    # If the pattern is valid, try to evaluate it.
    try:
        expansion = aeval(answer)
    except SyntaxError:
        return Score(
            value=INCORRECT,
            answer=format_answer(answer),
            explanation="String not valid math expression",
        )
    except Exception as e:
        # Catch any other potential errors from eval()
        return Score(
            value=INCORRECT,
            answer=format_answer(answer),
            explanation=f"An unexpected error occurred during evaluation of expression: {e}",
        )

    # If eval() was successful, check if the result equals the target.
    if expansion == target_number:
        print("equals target")
        return Score(
            value=CORRECT,
            answer=format_answer(answer),
            explanation="Valid pattern and equals target",
        )
    else:
        return Score(
            value=INCORRECT,
            answer=format_answer(answer),
            explanation="Doesn't equal target",
        )


@scorer(metrics=[accuracy(), stderr()])
def expression_scorer():
    """Extracts expression from the model output, parses the expresssion and checks it is correct.

    This scorer expects to find a last line with the format ANSWER: $EXPRESSION.
    It extracts the expression from this line, ensures it is a valid maths expression
    using only the numbers in the set provided in the question and the addition and
    multiplication operators. It then checks if the string expression evaluates to
    the target solution. If it does it labels the answer as CORRECT, if the output failed at
    any prior step the answer is labelled as INCORRECT.
    """
    # aeval = Interpreter()

    async def score(state: TaskState, target: Target):
        match = re.search(AnswerPattern.LINE, state.output.completion)
        if match:
            answer = match.group(1).replace(" ", "")
        else:
            return Score(
                value=INCORRECT,
                explanation="Answer not found in model output: "
                + f"{state.output.completion}",
            )
        return score_expression(state, answer)

    return score


@scorer(metrics=[accuracy(), stderr()])
def agent_expression_scorer():
    """Parses the expresssion submitted by an agent and checks it is correct.

    ReAct agent submits its final answer using the `submit` tool. It should
    only supply the maths expression as an argument. This scorer ensures it is a
    valid maths expression using only the numbers in the set provided in the question
    and the addition and multiplication operators. It then checks if the string expression
    evaluates to the target solution. If it does it labels the answer as CORRECT, if the
    output failed at any prior step the answer is labelled as INCORRECT.
    """

    async def score(state: TaskState, target: Target):
        expression = state.output.completion.replace(" ", "")
        return score_expression(state, expression)

    return score
