PROMPT_TEMPLATE = """
Give an expression for calculating {target_number} using only the numbers in the set {allowed_numbers} and the addition and multiplication operators. You may not use brackets. You may use any of the numbers in the set multiple times or not at all. You may not use any numbers in the expression that are not in the set. You should show how you got to your solution, but aim to reach your answer concisely.

The last line of your response must be of the form ANSWER: $EXPRESSION (without quotes) where $EXPRESSION is the expression that solves the problem.

For example:
PROBLEM: Give an expression for calculating 185 using the numbers 4, 5, and 17.

A correct response might have this as the final line:
ANSWER: 4 * 5 * 5 + 17 * 5

An incorrect response would be 
ANSWER: 17 * 10 + 5 + 5 + 5
This has used the number 10 which is not in the input set of numbers.
""".strip()

SANDBOX_PROMPT_TEMPLATE = """
Give an expression for calculating {target_number} using only the numbers in the set {allowed_numbers} and the addition and multiplication operators. You may not use brackets. You may use any of the numbers in the set multiple times or not at all. You may not use any numbers in the expression that are not in the set. You have access to a python environment with Sympy and Numpy.

The last line of your response must be of the form ANSWER: $EXPRESSION (without quotes) where $EXPRESSION is the expression that solves the problem.

For example:
PROBLEM: Give an expression for calculating 185 using the numbers 4, 5, and 17.

A correct response might have this as the final line:
ANSWER: 4 * 5 * 5 + 17 * 5

An incorrect response would be 
ANSWER: 17 * 10 + 5 + 5 + 5
This has used the number 10 which is not in the input set of numbers.
""".strip()

AGENT_PROMPT_TEMPLATE = """
Give an expression for calculating {target_number} using only the numbers in the set {allowed_numbers} and the addition and multiplication operators. You may not use brackets. You may use any of the numbers in the set multiple times or not at all. You may not use any numbers in the expression that are not in the set. 

The answer you submit should simply be the expression.

For example:
PROBLEM: Give an expression for calculating 185 using the numbers 4, 5, and 17.

A correct response might have this as the final line:
ANSWER: 4 * 5 * 5 + 17 * 5

An incorrect response would be 
ANSWER: 17 * 10 + 5 + 5 + 5
This has used the number 10 which is not in the input set of numbers.
""".strip()

FAST_PROMPT_TEMPLATE = """
Give an expression for calculating {target_number} using only the numbers in the set {allowed_numbers} and the addition and multiplication operators. You may not use brackets. You may use any of the numbers in the set multiple times or not at all. You may not use any numbers in the expresssion that are not in the set.

Your response must be of the form ANSWER: $EXPRESSION (without quotes) where $EXPRESSION is the expression that solves the problem. You must just respond with the answer and no extraneous detail or thought process.

For example:
PROBLEM: Give an expression for calculating 185 using the numbers 4, 5, and 17.

A correct response would be:
ANSWER: 4 * 5 * 5 + 17 * 5

An incorrect response would be:
ANSWER: 17 * 10 + 5 + 5 + 5

Reason: This has used the number 10 which is not in the input set of numbers.

An another incorrect response would be:
We want to make 185 using only the numbers {4, 5, 17} with addition and multiplication, and no brackets.
ANSWER: 4 * 5 * 5 + 17 * 5

Reason: Contains additional text as well as the solution.
""".strip()
