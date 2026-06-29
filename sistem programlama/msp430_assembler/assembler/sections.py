class Section:
    def __init__(self, name, type_):
        self.name = name
        self.type = type_  # 'text', 'data', 'bss', or 'sect'
        self.content = []
        self.pc = 0
        self.address = 0  # Will be set during linking
        self.labels = []
    def add_content(self, value, size=2):
        self.content.append((self.pc, value))
        self.pc += size

    def reserve_space(self, size):
        self.pc += size
    def add_label(self, value):
        self.labels.append((self.pc, value))
# Global section variables
text_section = Section(".text", "text")
data_section = Section(".data", "data")
bss_section = Section(".bss", "bss")

sections = {
    ".text": text_section,
    ".data": data_section,
    ".bss": bss_section
}

# Global symbol table
symbols = {}
data = {}
data_names = {}

def reset_globals():
    global symbols, data, data_names
    symbols = {}
    data = {}
    data_names = {}
    
# Default current section
current_section = text_section
