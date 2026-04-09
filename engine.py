from sympy import sympify, symbols, Eq, solve, diff, integrate, Matrix, simplify, solveset, S, pi

x = symbols('x')

# 🔹 Expression Solver
def solve_expression(expr):
    try:
        return str(sympify(expr))
    except:
        return "Invalid expression"


# 🔹 Equation Solver
def solve_equation(equation):
    try:
        left, right = equation.split('=')
        eq = Eq(sympify(left), sympify(right))
        solution = solve(eq, x)

        if solution:
            return f"x = {solution[0]}"
        else:
            return "No solution"
    except:
        return "Invalid equation"


# 🔹 Derivative Solver
def solve_derivative(expr):
    try:
        expr_clean = expr.replace('d/dx', '').strip()
        return str(diff(sympify(expr_clean), x))
    except:
        return "Invalid derivative"


# 🔹 Integral Solver
def solve_integral(expr):
    try:
        expr_clean = expr.replace('integral', '').replace('∫', '').strip()
        return str(integrate(sympify(expr_clean), x))
    except:
        return "Invalid integral"


# 🔹 Determinant Solver
def solve_determinant(expr):
    try:
        matrix = eval(expr)
        mat = Matrix(matrix)
        return str(mat.det())
    except:
        return "Invalid matrix"


# 🔹 Trigonometry Solver
def solve_trigonometry(expr):
    try:
        expr = sympify(expr)
        simplified = simplify(expr)
        return str(simplified.evalf())
    except:
        return "Invalid trigonometric expression"


# 🔹 Trigonometric Equation Solver
def solve_trig_equation(expr):
    try:
        left, right = expr.split('=')
        equation = sympify(left) - sympify(right)
        solution = solveset(equation, x, domain=S.Reals)
        return str(solution)
    except:
        return "Invalid trig equation"
