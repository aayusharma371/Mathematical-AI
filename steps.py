from sympy import symbols, Eq, sympify, solve, simplify

x = symbols('x')

def equation_steps(equation):
    steps = []

    left, right = equation.split('=')

    # Step 1: Given equation
    steps.append(f"Step 1: Given equation → {left} = {right}")

    # Step 2: Move RHS to LHS
    expr = sympify(left) - sympify(right)
    steps.append(f"Step 2: Move all terms to one side → {left} - ({right}) = 0")

    # Step 3: Simplify expression
    simplified_expr = simplify(expr)
    steps.append(f"Step 3: Simplify → {simplified_expr} = 0")

    # Step 4: Solve equation
    solution = solve(simplified_expr, x)

    if solution:
        steps.append(f"Step 4: Solve for x → x = {solution[0]}")
    else:
        steps.append("Step 4: No solution")

    return steps
