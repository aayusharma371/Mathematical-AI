import re

def convert_trig_degrees(text):
    # Convert degrees like sin 30 into radians for SymPy
    text = re.sub(r'sin\s*(\d+)', r'sin(\1*pi/180)', text)
    text = re.sub(r'cos\s*(\d+)', r'cos(\1*pi/180)', text)
    text = re.sub(r'tan\s*(\d+)', r'tan(\1*pi/180)', text)

    text = re.sub(r'sin\((\d+)\)', r'sin(\1*pi/180)', text)
    text = re.sub(r'cos\((\d+)\)', r'cos(\1*pi/180)', text)
    text = re.sub(r'tan\((\d+)\)', r'tan(\1*pi/180)', text)

    return text


def preprocess(text):
    text = text.lower().strip()

    replacements = {
        'plus': '+',
        'add': '+',
        'minus': '-',
        'subtract': '-',
        'into': '*',
        'multiply': '*',
        'times': '*',
        'divide': '/',
        'over': '/',
        'by': '',
        'what is': '',
        'calculate': '',
        'solve ': '',
        'find ': '',
        'equals': '='
    }

    for word, symbol in replacements.items():
        text = text.replace(word, symbol)

    text = convert_trig_degrees(text)

    # Convert 2x -> 2*x
    text = re.sub(r'(\d)([a-z])', r'\1*\2', text)
    text = re.sub(r'\s+', ' ', text)

    text = text.replace('determinant of', '')
    text = text.replace('det of', '')
    text = text.replace('det', '')

    return text.strip()
