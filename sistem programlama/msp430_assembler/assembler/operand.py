import re
from .opcodes import REGISTERS
from .sections import symbols

def parse_operand(operand, labels):
    operand = operand.strip()
    operand_upper = operand.upper()

    # Check if operand is a symbol first
    if operand_upper in symbols:
        # For .ref symbols (value = 0), use absolute addressing mode
        if symbols[operand_upper] == 0:
            return 0, 2  # Return 0 as value and mode 2 (absolute)
        return symbols[operand_upper], 1
    if operand_upper in REGISTERS:
        return REGISTERS[operand_upper], 0

    elif operand.startswith("#"):
        value_str = operand[1:].strip()
        value_str_upper = value_str.upper()

        if value_str_upper in labels:
            return labels[value_str_upper], 1
        if value_str_upper in symbols:
            return symbols[value_str_upper], 1

        if len(value_str) >= 3 and value_str.startswith("'") and value_str.endswith("'"):
            if value_str == "''":
                value = 0
            elif value_str == "''''":
                value = ord("'")
            else:
                value = ord(value_str[1])
            return value, 1

        if re.match(r"^0[bB][01]+$", value_str):
            return int(value_str, 2), 1
        elif re.match(r"^[01]+[Bb]$", value_str):
            return int(value_str[:-1], 2), 1
        elif re.match(r"^[0-7]+[Qq]$", value_str):
            return int(value_str[:-1], 8), 1
        elif re.match(r"^0[0-7]+$", value_str) and not re.search(r"[89]", value_str):
            return int(value_str, 8), 1
        elif re.match(r"^0[xX][0-9a-fA-F]+$", value_str):
            return int(value_str, 16), 1
        elif re.match(r"^[0-9A-Fa-f]+[Hh]$", value_str):
            return int(value_str[:-1], 16), 1

        try:
            return int(value_str, 10), 1
        except ValueError:
            raise ValueError(f"Geçersiz immediate değer: {value_str}")

    elif operand.startswith("&"):
        value_str = operand[1:].strip()
        if value_str.upper() in labels:
            return labels[value_str.upper()], 10
        if value_str.upper() in symbols:
            return symbols[value_str.upper()], 10
        try:
            return int(value_str, 0), 10
        except ValueError:
            raise ValueError(f"Geçersiz absolute operand: {value_str}")

    elif re.match(r"^[-+]?\d+\(R[0-9]+\)$", operand, re.IGNORECASE):
        offset, reg = re.findall(r"([-+]?\d+)\((R[0-9]+)\)", operand)[0]
        reg = reg.upper()
        if reg in REGISTERS:
            return (REGISTERS[reg], int(offset)), 4

    elif operand_upper in labels:
        return labels[operand_upper], 5
    elif operand_upper in symbols:
        return symbols[operand_upper], 5

    elif re.match(r"^\(R[0-9]+\)$", operand, re.IGNORECASE):
        reg = operand.strip("()").upper()
        if reg in REGISTERS:
            return REGISTERS[reg], 6

    elif re.match(r"^\(?R[0-9]+\+\)?$", operand, re.IGNORECASE) or operand.startswith("@R"):
        reg = operand.replace("@", "").replace("(", "").replace(")+", "").replace("+", "").upper()
        if reg in REGISTERS:
            return REGISTERS[reg], 7

    raise ValueError(f"Bilinmeyen operand/adresleme modu: {operand}")