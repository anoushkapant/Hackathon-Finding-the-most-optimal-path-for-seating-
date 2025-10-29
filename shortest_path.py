import random
import networkx as nx
import matplotlib.pyplot as plt

#Configuration

N_A = 22 # Number of nodes in Row A
N_B = 16  # Number of nodes in Row B
T = 160  # Total steps in traversal

class Node:
    def __init__(self, label, weight):
        self.label = label
        self.weight = weight
        self.freq_target = int(weight / 10 * T)
        self.visits = 0
        self.neighbors = []

    def __repr__(self):
        return f"{self.label}({self.weight})"


# Deterministic Test Setup

nodes_a = [
    Node("A0", 5),
    Node("A1", 5),
    Node("A2", 5),
    Node("A3", 5),
    Node("A4", 4),
    Node("A5", 5),
    Node("A6", 6),
    Node("A7", 6),
    Node("A8", 3),
    Node("A9", 2),
    Node("A10",4),
    Node("A11",4),
    Node("A12",4),
    Node("A13",5),
    Node("A14",5),
    Node("A15",6),
    Node("A16",5),
    Node("A17",5),
    Node("A18",6),
    Node("A19",0),
    Node("A20",3),
    Node("A21",4)
]

nodes_b = [
    Node("B0",5),
    Node("B1",1),
    Node("B2",7),
    Node("B3",6),
    Node("B4",7),
    Node("B5",5),
    Node("B6",5),
    Node("B7",0),
    Node("B8",6),
    Node("B9",6),
    Node("B10",6),
    Node("B11",6),
    Node("B12",5),
    Node("B13",5),
    Node("B14",7),
    Node("B15",1)
    ]


#Connect Nodes Horizontally

for i in range(len(nodes_a) - 1):
    nodes_a[i].neighbors.append(nodes_a[i + 1])
    nodes_a[i + 1].neighbors.append(nodes_a[i])

for j in range(len(nodes_b) - 1):
    nodes_b[j].neighbors.append(nodes_b[j + 1])
    nodes_b[j + 1].neighbors.append(nodes_b[j])


# Connect Nodes Across Rows
for i, node_a in enumerate(nodes_a):
    j = int(i * len(nodes_b) / len(nodes_a))
    node_b = nodes_b[min(j, len(nodes_b) - 1)]
    node_a.neighbors.append(node_b)
    node_b.neighbors.append(node_a)

# -----------------------------
# 🚶 Weighted Traversal Logic
# -----------------------------
def traverse(start_node):
    path = [start_node.label]
    current = start_node
    for _ in range(T):
        candidates = [n for n in current.neighbors if n.visits < n.freq_target]
        if not candidates:
            break
        next_node = max(candidates, key=lambda n: n.weight / (1 + n.visits))
        next_node.visits += 1
        current = next_node
        path.append(current.label)
    return path

start_node = max(nodes_a + nodes_b, key=lambda n: n.weight)
path = traverse(start_node)


#Display Results

print("\nTraversal Path:")
print(" -> ".join(path))

print("\nNode Visitation Summary:")
for node in nodes_a + nodes_b:
    print(f"{node.label}: visited {node.visits}/{node.freq_target} (weight={node.weight})")

# Draw the Graph
def draw_graph():
    G = nx.Graph()
    pos = {}

    # Add nodes and positions
    for i, node in enumerate(nodes_a):
        G.add_node(node.label)
        pos[node.label] = (i, 1)

    for j, node in enumerate(nodes_b):
        G.add_node(node.label)
        pos[node.label] = (j * len(nodes_a) / len(nodes_b), 0)

    # Add edges
    for node in nodes_a + nodes_b:
        for neighbor in node.neighbors:
            G.add_edge(node.label, neighbor.label)

    # Draw
    plt.figure(figsize=(10, 5))
    nx.draw(G, pos, with_labels=True, node_color='lightblue',
            node_size=1200, font_size=10, font_weight='bold')
    plt.title("Weighted Node Graph")
    plt.show()

import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import numpy as np
import random

# ... (your Node class, node setup, and traverse() function as before) ...

# Run traversal and get path
start_node = max(nodes_a + nodes_b, key=lambda n: n.weight)
for node in nodes_a + nodes_b:
    node.visits = 0
path = traverse(start_node)

# Build the graph for drawing
G = nx.Graph()
pos = {}
for i, node in enumerate(nodes_a):
    G.add_node(node.label)
    pos[node.label] = (i, 1)
for j, node in enumerate(nodes_b):
    G.add_node(node.label)
    pos[node.label] = (j * len(nodes_a) / len(nodes_b), 0)

# Add horizontal edges
for node in nodes_a + nodes_b:
    for neighbor in node.neighbors:
        G.add_edge(node.label, neighbor.label, weight=1)

# Add at most 10 random A-to-B edges per A node
random.seed(42)  # For reproducibility
ab_edges = []
for a in nodes_a:
    b_choices = random.sample(nodes_b, min(10, len(nodes_b)))
    for b in b_choices:
        if not G.has_edge(a.label, b.label):
            G.add_edge(a.label, b.label, weight=1)
        ab_edges.append((a.label, b.label))

# Prepare the traversal path as edges
path_edges = [(path[i], path[i+1]) for i in range(len(path)-1)]
cmap = plt.cm.get_cmap('rainbow', len(path_edges))
fig, ax = plt.subplots(figsize=(16, 8))
label2node = {node.label: node for node in nodes_a + nodes_b}

def draw_base():
    ax.clear()
    # Draw all nodes
    nx.draw(G, pos, ax=ax, with_labels=False, node_color='lightgray', node_size=1600)
    # Draw all A-to-B edges in gray
    nx.draw_networkx_edges(G, pos, edgelist=ab_edges, edge_color='lightgray', width=1, ax=ax)
    # Draw horizontal edges in lightgray
    horiz_edges = []
    for node in nodes_a + nodes_b:
        for neighbor in node.neighbors:
            if (node.label, neighbor.label) not in ab_edges:
                horiz_edges.append((node.label, neighbor.label))
    nx.draw_networkx_edges(G, pos, edgelist=horiz_edges, edge_color='lightgray', width=1, ax=ax)
    ax.axis('off')

def animate(i):
    draw_base()
    # Update visit counts up to this step
    for node in nodes_a + nodes_b:
        node.visits = 0
    for label in path[:i+1]:
        label2node[label].visits += 1
    # Draw traversed edges up to step i
    if i > 0:
        nx.draw_networkx_edges(
            G, pos, edgelist=path_edges[:i],
            edge_color=[cmap(j) for j in range(i)], width=4, ax=ax
        )
    # Highlight current node
    nx.draw_networkx_nodes(
        G, pos, nodelist=[path[i]], node_color='orange', node_size=1800, ax=ax
    )
    # Draw all nodes with visit counts as labels
    labels = {}
    for node in nodes_a + nodes_b:
        labels[node.label] = f"{node.label}\n{node.visits}/{node.freq_target}"
    nx.draw_networkx_labels(
        G, pos, labels=labels, font_color='black', font_weight='bold', font_size=11, ax=ax
    )
    ax.set_title(f"Step {i+1}/{len(path)}: {path[i]}", fontsize=18)

ani = FuncAnimation(fig, animate, frames=len(path), interval=400, repeat=False)
plt.show()

# To save as GIF or MP4, uncomment one of the following:
ani.save('combined_traversal.gif', writer='pillow')
ani.save('combined_traversal.mp4', writer='ffmpeg')

# Draw the final frame and save as PDF
draw_base()
# Optionally, draw the full traversal path and highlight the last node
nx.draw_networkx_edges(
    G, pos, edgelist=path_edges,
    edge_color=[cmap(j) for j in range(len(path_edges))], width=4, ax=ax
)
nx.draw_networkx_nodes(
    G, pos, nodelist=[path[-1]], node_color='orange', node_size=1800, ax=ax
)
labels = {}
for node in nodes_a + nodes_b:
    labels[node.label] = f"{node.label}\n{node.visits}/{node.freq_target}"
nx.draw_networkx_labels(
    G, pos, labels=labels, font_color='black', font_weight='bold', font_size=11, ax=ax
)
ax.set_title(f"Final Step: {path[-1]}", fontsize=18)

plt.savefig("final_graph.pdf", bbox_inches='tight')
plt.close()