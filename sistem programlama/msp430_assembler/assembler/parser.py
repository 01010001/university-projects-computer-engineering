
from .sections import symbols
from .sections import sections, symbols, text_section, data_section, bss_section, Section
def first_pass(lines):
    global current_section, symbols
    labels = {}
    remainder_lines = []
    symbol_names = {}
    # Reset all sections and symbols
    for sect in sections.values():
        sect.pc = 0
        sect.content = []
    current_section = text_section
    for line in lines:
        if ":" in line:
            label_part, remainder = line.split(":", 1)
            label = label_part.strip().upper()
            print(label)
            if label in labels:
                raise ValueError(f"Aynı isimde birden fazla etiket var: {label}")
            labels[label] = current_section.pc
            line = remainder.strip()
            if not line:
                continue
        if line.startswith("."):
            tokens = line.split()
            directive = tokens[0].lower()
            if directive == ".text":
                current_section = text_section
            elif directive == ".data":
                current_section = data_section
            elif directive == ".bss":
                current_section = bss_section
            elif directive == ".sect":
                if len(tokens) < 2:
                    raise ValueError(".sect directive requires a section name")
                sect_name = tokens[1].strip('"')
                if sect_name not in sections:
                    sections[sect_name] = Section(sect_name, "sect")
                current_section = sections[sect_name]
            elif directive == ".usect":
                if len(tokens) < 3:
                    raise ValueError(".usect directive requires section name and size")
                sect_name = tokens[1].strip('"')
                size = int(tokens[2], 0)
                if sect_name not in sections:
                    sections[sect_name] = Section(sect_name, "bss")
                sections[sect_name].reserve_space(size)
            elif directive in [".def", ".global"]:
                if len(tokens) < 2:
                    raise ValueError(f"{directive} directive requires a symbol name")
                symbol = tokens[1].upper()
                symbols[symbol] = 0  # Placeholder, actual value will be resolved later
                symbol_names[symbol] = 'def'
                labels[symbol] = 0000
            elif directive == ".ref":
                if len(tokens) < 2:
                    raise ValueError(".ref directive requires a symbol name")
                # Just mark as referenced, no action needed in first pass
                symbol = tokens[1].upper()
                symbols[symbol] = 0  # Placeholder, actual value will be resolved later
                symbol_names[symbol] = 'ref'
            elif directive == ".word":
                current_section.reserve_space(2 * len(tokens[1:]))
            elif directive == ".byte":
                current_section.reserve_space(len(tokens[1:]))
            elif directive == ".string":
                string_val = "".join(tokens[1:]).replace('"','')
                current_section.reserve_space(len(string_val))
            else:
                raise ValueError(f"Bilinmeyen direktif: {directive}")
        else:
            tokens = line.split()
            if len(tokens) >= 3 and tokens[1].lower() in [".set", ".equ"]:
                symbol = tokens[0].upper()
                symbol_names[symbol] = 'set'
                try:
                    if tokens[2].upper() in symbols:
                        value = symbols[tokens[2].upper()]
                    else:
                        value = int(tokens[2], 0)
                    symbols[symbol] = current_section.pc
                except ValueError:
                    raise ValueError(f"Geçersiz {tokens[1]} değeri: {tokens[2]}")
            else:
                current_section.reserve_space(2)
        
        remainder_lines.append(line)
    return labels, remainder_lines, symbol_names
