import pytest
from parser import preprocess
from classifier import detect_type
from engine import (
    solve_expression, solve_equation, solve_derivative, 
    solve_integral, solve_determinant, solve_trigonometry, solve_trig_equation
)
from steps import equation_steps

# White Box: Parser coverage
def test_preprocess_expression():
    assert preprocess('what is 5 plus 3') == '5 + 3'
    assert preprocess('solve 2*x + 3 = 7') == '2*x + 3 = 7'
    assert preprocess('sin 30') == 'sin(30*pi/180)'  # Trig conversion

def test_preprocess_trig_deg():
    assert 'pi/180' in preprocess('cos 60 degrees')

# White Box: Classifier branches
def test_detect_types():
    assert detect_type('2*x + 3 = 7') == 'equation'
    assert detect_type('det [[1,2],[3,4]]') == 'determinant'
    assert detect_type('sin x = 0') == 'trig_equation'
    assert detect_type('derivative x^2') == 'derivative'
    assert detect_type('integral x') == 'integral'
    assert detect_type('5+3') == 'expression'

# White Box: Engine paths (happy/error)
def test_solve_expression_valid():
    assert solve_expression('5+3') == '8'

def test_solve_expression_invalid():
    assert 'Invalid' in solve_expression('invalid^^')

def test_solve_equation_valid():
    assert 'x = 2' in solve_equation('2*x + 3 = 7')

def test_solve_determinant_valid():
    assert solve_determinant('[[1,2],[3,4]]') == '-2'  # det = 1*4-2*3 = -2

def test_solve_determinant_invalid():
    assert 'Invalid' in solve_determinant('invalid')

# White Box: Steps function paths
def test_equation_steps():
    steps = equation_steps('2*x + 3 = 7')
    assert len(steps) >= 4
    assert 'Given equation' in steps[0]
    assert 'x = 2' in steps[-1]

print('White Box tests created successfully')
