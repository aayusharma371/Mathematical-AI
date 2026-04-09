def detect_type(text):
    text = text.lower()

    if 'det' in text or 'determinant' in text:
        return 'determinant'

    elif any(func in text for func in ['sin', 'cos', 'tan', 'cot', 'sec', 'csc']):
        if '=' in text:
            return 'trig_equation'
        return 'trigonometry'

    elif '=' in text:
        return 'equation'

    elif 'derivative' in text:
        return 'derivative'

    elif 'integral' in text:
        return 'integral'

    else:
        return 'expression'
