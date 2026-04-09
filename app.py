from flask import Flask, render_template, request, jsonify
from parser import preprocess
from classifier import detect_type
from engine import (
    solve_expression,
    solve_equation,
    solve_derivative,
    solve_integral,
    solve_determinant,
    solve_trigonometry,
    solve_trig_equation
)
from steps import equation_steps

app = Flask(__name__)


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/solve', methods=['POST'])
def solve():
    data = request.get_json()
    question = data.get('question', '').strip()

    if not question:
        return jsonify({'error': 'Please enter a question'}), 400

    try:
        processed = preprocess(question)
        qtype = detect_type(processed)

        # 🔥 Centralized logic (BEST PRACTICE)
        if qtype == "determinant":
            result = solve_determinant(processed)
            steps = [f"Compute determinant of {processed}"]

        elif qtype == "trig_equation":
            result = solve_trig_equation(processed)
            steps = [f"Solve trigonometric equation: {processed}"]

        elif qtype == "trigonometry":
            result = solve_trigonometry(processed)
            steps = [f"Simplify trigonometric expression: {processed}"]

        elif qtype == "equation":
            result = solve_equation(processed)
            steps = equation_steps(processed)

        elif qtype == "derivative":
            expr = processed.replace("derivative", "")
            result = solve_derivative(expr)
            steps = [f"Differentiate {expr}"]

        elif qtype == "integral":
            expr = processed.replace("integral", "")
            result = solve_integral(expr)
            steps = [f"Integrate {expr}"]

        else:
            result = solve_expression(processed)
            steps = [f"Evaluate {processed}"]

        return jsonify({
            'question': question,
            'processed': processed,
            'result': result,
            'steps': steps   # 🔥 IMPORTANT (UI upgrade)
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 400


if __name__ == '__main__':
    app.run(debug=True, port=5000)