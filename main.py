from parser import preprocess
from engine import solve_expression, solve_equation

def solve_question(question):
    # Step 1: Convert English → Math
    processed = preprocess(question)
    print("Processed:", processed)   # debug

    # Step 2: Decide type
    if '=' in processed:
        result = solve_equation(processed)
    else:
        result = solve_expression(processed)

    return result


# Test
print(solve_question("what is 5 plus 3"))
print(solve_question("solve 2*x + 3 = 7"))
