import random
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

def generate_random_dfa():
    # Rastgele bir DFA oluşturma
    num_states = random.randint(5, 7)  # Minimum durum sayısı 5, maksimum 7
    alphabet = ['a', 'b', 'c']  # Giriş alfabesi genişletildi

    # Durumlar ve geçişler
    states = [f"q{i}" for i in range(num_states)]
    start_state = random.choice(states)
    accept_states = random.sample(states, random.randint(1, num_states // 2))

    transitions = {}
    for state in states:
        for symbol in alphabet:
            next_state = random.choice(states)
            transitions[(state, symbol)] = next_state

    # Başlangıç durumu garanti altına al
    if start_state not in states:
        states.append(start_state)

    return states, alphabet, start_state, accept_states, transitions

def visualize_dfa(states, alphabet, start_state, accept_states, transitions):
    # DFA'yı görselleştirme
    G = nx.DiGraph()

    # Durumları ve geçişleri ekleyin
    for (state, symbol), next_state in transitions.items():
        G.add_edge(state, next_state, label=symbol)

    pos = nx.spring_layout(G)  # Durumların pozisyonlarını belirleyin

    # Durumları çizin
    nx.draw_networkx_nodes(G, pos, node_size=700, node_color="lightblue")
    nx.draw_networkx_labels(G, pos, labels={state: state for state in states})

    # Başlangıç durumunu işaretle ve çiz
    if start_state in states:
        nx.draw_networkx_nodes(G, pos, nodelist=[start_state], node_color="green", node_size=700)
    else:
        raise ValueError("Başlangıç durumu DFA içinde bulunamadı.")

    # Kabul durumlarını işaretleyin
    nx.draw_networkx_nodes(G, pos, nodelist=accept_states, node_color="orange")

    # Geçişleri çizin
    nx.draw_networkx_edges(G, pos, arrows=True, arrowstyle="-|>", arrowsize=15)
    edge_labels = nx.get_edge_attributes(G, 'label')
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels)

    plt.title("DFA Visualization")
    plt.axis("off")
    plt.show()

def generate_turing_machine_from_dfa(states, alphabet, start_state, accept_states, transitions):
    # DFA'dan bir Turing makinesi oluşturma
    tape_alphabet = alphabet + ["_"]  # Bant alfabesi, boşluk sembolü "_" eklendi

    turing_transitions = {}
    for (state, symbol), next_state in transitions.items():
        turing_transitions[(state, symbol)] = (next_state, symbol, "R")  # Sağ hareket (R)

    for state in accept_states:
        turing_transitions[(state, "_")] = ("HALT", "_", "R")  # Kabul durumu

    return states + ["HALT"], tape_alphabet, start_state, accept_states, turing_transitions

def visualize_turing_machine_with_animation(states, tape_alphabet, start_state, accept_states, transitions):
    # Turing makinesini animasyonlu görselleştirme
    fig, ax = plt.subplots()
    tape = ["_"] * 10 + list(random.choices(tape_alphabet[:-1], k=5)) + ["_"] * 10
    head_position = 10
    current_state = start_state

    def update(frame):
        nonlocal head_position, current_state
        ax.clear()

        # Bantı çiz
        ax.set_xlim(-1, len(tape) + 1)
        ax.set_ylim(-1, 1)
        ax.axis("off")
        for i, symbol in enumerate(tape):
            rect = plt.Rectangle((i, 0), 1, 1, fill=None, edgecolor="black")
            ax.add_patch(rect)
            ax.text(i + 0.5, 0.5, symbol, ha="center", va="center")

        # Kafayı çiz
        ax.arrow(head_position + 0.5, -0.2, 0, 0.1, head_width=0.3, head_length=0.2, fc="red", ec="red")

        # Mevcut durumu yazdır
        ax.text(0.5, -0.5, f"Current State: {current_state}", ha="left", va="center", fontsize=12)

        # Geçişi uygula
        if current_state != "HALT":
            symbol_under_head = tape[head_position]
            if (current_state, symbol_under_head) in transitions:
                next_state, write_symbol, move = transitions[(current_state, symbol_under_head)]
                tape[head_position] = write_symbol
                head_position += 1 if move == "R" else -1
                current_state = next_state

    ani = FuncAnimation(fig, update, frames=50, interval=1000, repeat=False)  # Hareket süresini yavaşlatmak için interval 1000
    plt.show()

# DFA Görselleştirme
states, alphabet, start_state, accept_states, transitions = generate_random_dfa()
visualize_dfa(states, alphabet, start_state, accept_states, transitions)

# DFA'dan Turing Makinesi oluştur ve animasyonlu görselleştir
states, tape_alphabet, start_state, accept_states, turing_transitions = generate_turing_machine_from_dfa(states, alphabet, start_state, accept_states, transitions)
visualize_turing_machine_with_animation(states, tape_alphabet, start_state, accept_states, turing_transitions)
