import csv  # noqa
import random
from dataclasses import asdict, dataclass, fields
from enum import Enum
from pathlib import Path

from inspect_ai.dataset import Sample

from inspect_maths_eval.config import DATASET_PATH


class Difficulty(str, Enum):
    """Difficulty of the maths problem."""

    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


@dataclass
class MathsProblem:
    """Defines the maths problem."""

    allowed_numbers: set[int]  # integer set used in expression
    expression: str  # possible expression that evaluates to `result`
    target_number: int  # result that expression must evaluate to
    number_of_operations: int
    difficulty: Difficulty

    def to_dict_without_expression(self) -> dict:
        """Convert to dictionary and drop expression field.

        This will avoid possibility of accidentally revealing the answer to an LLM.
        """
        return {k: v for k, v in asdict(self).items() if k != "expression"}

    def to_sample(self) -> Sample:
        """Convert to `Sample`."""
        return Sample(input="", metadata=self.to_dict_without_expression())

    @classmethod
    def from_record(cls, record: dict[str, str]):
        """Create instance from csv row."""
        try:
            return cls(
                allowed_numbers={
                    int(num) for num in record["allowed_numbers"].split(",")
                },
                expression=record["expression"],
                target_number=int(record["target_number"]),
                number_of_operations=int(record["number_of_operations"]),
                difficulty=Difficulty(record["difficulty"]),
            )
        except Exception as e:
            raise ValueError(f"Failed to create {cls.__name__} from record: {e}") from e

    def to_record(self) -> dict[str, str]:
        """Format fields to strings for saving to file."""
        d = asdict(self)
        d["allowed_numbers"] = ",".join(map(str, sorted(d["allowed_numbers"])))
        return d


def record_to_sample(record: dict) -> Sample:
    """Create a Sample object from dataset csv file row."""
    return MathsProblem.from_record(record).to_sample()


def generate_maths_problem(
    difficulty: Difficulty = Difficulty.MEDIUM,
    number_of_operations: int = 4,
    set_size: int = 3,
) -> MathsProblem:
    """Generate a maths problem."""
    allowed_numbers = [str(num) for num in random.sample(range(1, 20), k=set_size)]
    numbers = random.choices(population=allowed_numbers, k=number_of_operations)
    operation_choices = random.choices(["+", "*"], k=number_of_operations - 1) + [""]

    expression = ""

    for num, op in zip(numbers, operation_choices):
        expression += num + op
    return MathsProblem(
        allowed_numbers={int(num) for num in allowed_numbers},
        expression=expression,
        target_number=eval(expression),
        number_of_operations=number_of_operations,
        difficulty=difficulty,
    )


def generate_samples(num_problems: int) -> list[Sample]:
    """Generate a list of Samples containing MathsProblems."""
    return [generate_maths_problem().to_sample() for _ in range(num_problems)]


def generate_dataset() -> list[MathsProblem]:
    """Generatate a dataset of maths problems."""
    easy_examples = [
        generate_maths_problem(number_of_operations=3, difficulty=Difficulty.EASY)
        for _ in range(10)
    ]
    medium_examples = [
        generate_maths_problem(number_of_operations=6, difficulty=Difficulty.MEDIUM)
        for _ in range(10)
    ]
    hard_examples = [
        generate_maths_problem(
            number_of_operations=10, set_size=6, difficulty=Difficulty.HARD
        )
        for _ in range(10)
    ]
    examples = easy_examples + medium_examples + hard_examples
    return examples


def save_dataset(dataset: list[MathsProblem], file_path: Path):
    """Save a dataset of maths problems to a csv file."""
    with open(file_path, "w", newline="") as csvfile:
        fieldnames = [field.name for field in fields(MathsProblem)]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for example in dataset:
            row = example.to_record()
            writer.writerow(row)


if __name__ == "__main__":
    """Generate a new set of maths problems."""
    dataset = generate_dataset()
    save_dataset(dataset, file_path=DATASET_PATH)
