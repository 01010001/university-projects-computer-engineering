from .sections import text_section, data_section, bss_section
def add_to_memory():
    # MSP430 için 64KB bellek (0x0000 - 0xFFFF)
    memory_size = 0x10000  # 64KB
    memory = [0xFFFF] * (memory_size // 2)  # Word adresleme
    
    # Text section'ı belleğe yerleştir (0x200 adresinden başlar)
    for addr, content in text_section.content:
        mem_index = addr // 2  
        if 0 <= mem_index < len(memory):
            memory[mem_index] = content
    
    # Data section'ı belleğe yerleştir
    for addr, content in data_section.content:
        mem_index = addr // 2
        if 0 <= mem_index < len(memory):
            memory[mem_index] = content
    
    # BSS section için 0x0000 yaz
    for addr, size in bss_section.content:
        for i in range(size):
            mem_index = (addr + i) // 2
            if 0 <= mem_index < len(memory):
                memory[mem_index] = 0x0000
    
    return memory
