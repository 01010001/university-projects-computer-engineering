OPCODES = {
    "MOV.W": 0x4000, 
    "ADD.W": 0x5000, 
    "SUB.W": 0x8000, 
    "CMP.W": 0x9000, 
    "BIC.W": 0xC000,
    "BIS.W": 0xD000, 
    "XOR.W": 0xE000, 
    "JNE": 0x2000,  # Jump if not equal/zero
    "JEQ": 0x2400,  # Jump if equal/zero
    "JNC": 0x2800,  # Jump if no carry/lower
    "JC":  0x2C00,  # Jump if carry/higher or same
    "JN":  0x3000,  # Jump if negative
    "JGE": 0x3400,  # Jump if greater or equal (N == V)
    "JL":  0x3800,  # Jump if less (N != V)
    "JMP": 0x3C00,  # Jump (unconditionally)
}

REGISTERS = {}
REGISTERS.update({"PC": 0, "SP": 1, "SR": 2, "CG1": 2, "CG2": 3})
REGISTERS.update({f"R{4+i}": 4+i for i in range(12)})
