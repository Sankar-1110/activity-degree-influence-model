import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import matplotlib.colors as mcolors

# =========================================================
# PARAMETERS
# =========================================================
N = 42
M = 3
ITERATIONS = 30
np.random.seed(42)

# =========================================================
# INITIAL LEANINGS
# =========================================================
nodes = list(range(N))
L_initial = {u: np.random.rand() for u in nodes}
L = L_initial.copy()

# =========================================================
# CREATE HOMOPHILIC NETWORK (NO FORCED CONNECTIVITY)
# =========================================================
G = nx.Graph()
G.add_nodes_from(nodes)

LEFT = [u for u in nodes if L_initial[u] < 0.5]
RIGHT = [u for u in nodes if L_initial[u] >= 0.5]

# Intra-group dense connections
for group in [LEFT, RIGHT]:
    for u in group:
        for v in group:
            if u != v and np.random.rand() < 0.25:
                G.add_edge(u, v)

# VERY FEW cross-group edges
for _ in range(int(0.1 * N)):
    u = np.random.choice(LEFT)
    v = np.random.choice(RIGHT)
    if not G.has_edge(u, v):
        G.add_edge(u, v)

neighbors = {u: list(G.neighbors(u)) for u in nodes}
degree = dict(G.degree())

# =========================================================
# ACTIVITY
# =========================================================
activity = {u: np.random.rand() for u in nodes}

# =========================================================
# INFLUENCE METRIC FUNCTIONS
# =========================================================
def normalize_degree(degree):
    log_deg = np.log1p(list(degree.values()))
    max_log = log_deg.max()
    return {
        u: np.log1p(degree[u]) / max_log if max_log > 0 else 0.0
        for u in degree
    }

def compute_influence(activity, norm_degree):
    return {u: activity[u] * norm_degree[u] for u in activity}

def social_update(u, L, influence, neighbors):
    num = influence[u] * L[u]
    den = influence[u]

    for v in neighbors[u]:
        num += influence[v] * L[v]
        den += influence[v]

    return num / den if den > 0 else L[u]

# =========================================================
# DYNAMICS (STORE TRAJECTORIES)
# =========================================================

history = {u: [L[u]] for u in nodes}

for _ in range(ITERATIONS):
    norm_degree = normalize_degree(degree)
    influence = compute_influence(activity, norm_degree)

    L_new = {}
    for u in nodes:
        L_new[u] = social_update(u, L, influence, neighbors)

    L = L_new

    for u in nodes:
        history[u].append(L[u])



def classify(leaning):
    if leaning < 0.4:
        return "Opposition"
    elif leaning <= 0.6:
        return "Neutral"
    else:
        return "Government"

groups = ["Opposition", "Neutral", "Government"]
group_nodes = {g: [] for g in groups}

for u in nodes:
    group_nodes[classify(L_initial[u])].append(u)


# =========================================================
# EMPHASIZED GROUP-WISE USER PLOTS (OPPOSITION & GOVERNMENT)
# =========================================================

import matplotlib.gridspec as gridspec

fig = plt.figure(figsize=(10, 10))

gs = gridspec.GridSpec(
    3, 1,
    height_ratios=[1, 1, 1],  # Opposition ↑ Neutral ↓ Government ↑
    hspace=0.35
)

axes = [
    fig.add_subplot(gs[0]),
    fig.add_subplot(gs[1], sharey=fig.axes[0]),
    fig.add_subplot(gs[2], sharey=fig.axes[0])
]

color_map = {
    "Opposition": ("lightskyblue", "steelblue"),
    "Neutral": ("lightgreen", "seagreen"),
    "Government": ("lightcoral", "firebrick")
}

for ax, group in zip(axes, groups):
    g_nodes = group_nodes[group]
    init_vals = [L_initial[u] for u in g_nodes]
    final_vals = [L[u] for u in g_nodes]

    light_color, dark_color = color_map[group]

    x = np.arange(len(g_nodes))
    width = 0.35

    ax.bar(x - width/2, init_vals, width,
           color=light_color, label="Initial")
    ax.bar(x + width/2, final_vals, width,
           color=dark_color, label="Final")

    
    title_fs = 12
    tick_fs = 12
    label_fs = 12

    ax.set_ylabel("Political Leaning", fontsize=label_fs)
    ax.set_ylim(0, 1.0)
    ax.set_xticks(x)
    ax.set_xlabel("User ID", fontsize=12)

    ax.set_xticklabels(g_nodes, fontsize=tick_fs)
    ax.grid(False)
    ax.legend(fontsize=10, loc="upper right")


plt.suptitle(
    "User-wise Political Leaning Evolution\n(Polar Groups Emphasized)",
    fontsize=13
)

plt.tight_layout(rect=[0, 0, 1, 0.94])
plt.show()


# =========================================================
# SELECT ~15 USERS (EXTREME → NEUTRAL + FEW NEUTRAL)
# =========================================================

selected_users = {
    "Opposition": [],
    "Government": [],
    "Neutral": []
}

for u in nodes:
    init_l = L_initial[u]
    final_l = L[u]

    # Extreme Opposition → Neutral
    if init_l < 0.2 and 0.38 <= final_l <= 0.45:
        selected_users["Opposition"].append(u)

    # Extreme Government → Neutral
    if init_l > 0.8 and 0.52 <= final_l <= 0.60:
        selected_users["Government"].append(u)

    # Stable Neutral users
    if 0.45 <= init_l <= 0.55 and 0.45 <= final_l <= 0.55:
        selected_users["Neutral"].append(u)

# Limit counts
selected_users["Opposition"] = selected_users["Opposition"][:7]
selected_users["Government"] = selected_users["Government"][:7]
selected_users["Neutral"] = selected_users["Neutral"][:1]

print("Selected users:")
for k, v in selected_users.items():
    print(f"{k}: {v}")
# =========================================================
# SINGLE TIME GRAPH (≈15 USERS)
# X-ticks every 5 secs, markers every 3 secs
# =========================================================



plt.figure(figsize=(11, 6))

time = np.arange(ITERATIONS + 1)

colors = {
    "Opposition": "steelblue",
    "Neutral": "seagreen",
    "Government": "firebrick"
}

label_map = {
    "Government": "P1",
    "Opposition": "P2",
    "Neutral": "Neutral"
}

marker_idx = np.arange(0, ITERATIONS + 1, 3)

# Plot users
for group, users in selected_users.items():
    for i, u in enumerate(users):
        plt.plot(
            time,
            history[u],
            color=colors[group],
            linewidth=2,
            alpha=0.8,
            marker='o',
            markevery=marker_idx,
            markersize=4,
            markeredgecolor='black',
            markeredgewidth=0.6,
            label=label_map[group] if i == 0 else ""
        )

# Neutral reference band
plt.axhspan(0.4, 0.6, color="gray", alpha=0.15, label="Neutral Zone")

# Axis labels (INCREASED FONT SIZE)
plt.xlabel("Time (Iterations)", fontsize=13)
plt.ylabel("Political Leaning", fontsize=13)

# Axis limits
plt.ylim(0, 1)

# X-axis ticks every 5 iterations
plt.xticks(np.arange(0, ITERATIONS + 1, 5), fontsize=13)
plt.yticks(fontsize=13)

# Legend
plt.legend(fontsize=12)

plt.grid(False)
plt.tight_layout()
plt.show()

# =========================================================
# TERMINAL OUTPUT
# =========================================================
print("\nUSER-WISE RESULTS\n")
print(f"{'User':>4} | {'Initial L':>9} | {'Updated L':>9} | {'Activity':>8} | {'Degree':>6}")
print("-" * 55)

for u in nodes:
    print(
        f"{u:>4} | "
        f"{L_initial[u]:>9.3f} | "
        f"{L[u]:>9.3f} | "
        f"{activity[u]:>8.3f} | "
        f"{degree[u]:>6}"
    )

# =========================================================
# VISUALIZATION: INITIAL vs UPDATED
# =========================================================
pos = nx.spring_layout(G, seed=42)
sizes = [degree[u] * 40 for u in nodes]
labels = {u: str(u) for u in nodes}

norm = mcolors.Normalize(vmin=0.0, vmax=1.0)
cmap = cm.coolwarm

init_colors = cmap(norm([L_initial[u] for u in nodes]))
final_colors = cmap(norm([L[u] for u in nodes]))

fig, axes = plt.subplots(1, 2, figsize=(18, 8))

# Initial
ax = axes[0]
nx.draw_networkx_edges(G, pos, alpha=0.25, ax=ax)
nx.draw_networkx_nodes(G, pos, node_color=init_colors, node_size=sizes, ax=ax)
nx.draw_networkx_labels(G, pos, labels=labels, font_size=8, ax=ax)
ax.set_title("Initial Political Leanings")
ax.axis("off")

# Updated (POLARIZED)
ax = axes[1]
nx.draw_networkx_edges(G, pos, alpha=0.25, ax=ax)
nx.draw_networkx_nodes(G, pos, node_color=final_colors, node_size=sizes, ax=ax)
nx.draw_networkx_labels(G, pos, labels=labels, font_size=8, ax=ax)
ax.set_title("Updated Political Leanings (Polarized)")
ax.axis("off")

# Shared colorbar
sm = cm.ScalarMappable(norm=norm, cmap=cmap)
sm.set_array([])
cbar = fig.colorbar(sm, ax=axes.ravel().tolist(), shrink=0.85)
cbar.set_label("Political Leaning (0 = Blue, 1 = Red)")

plt.suptitle(
    "Polarization via Homophily\n"
    "Node Size = Degree",
    fontsize=14
)

plt.show()
