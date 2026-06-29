def evaluate_expression(tokens):
    total = 0
    i = 0
    current_op = '+'

    while i < len(tokens):
        token = tokens[i]
        if token in ('+', '-'):
            current_op = token
        else:
            try:
                if token.startswith('0x'):  # Hexadecimal kontrolü
                    number = int(token, 16)
                elif token.startswith('0o'):  # Octal kontrolü
                    number = int(token, 8)
                else:
                    number = int(token)
                if current_op == '+':
                    total += number
                elif current_op == '-':
                    total -= number
            except ValueError:
                pass  # Sayıya çevrilemiyorsa atla
        i += 1

    return total