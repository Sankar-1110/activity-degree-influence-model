# Influence Metric for Updating Political Leaning in Social Networks

## 📌 Project Overview
This project implements a **network-based influence metric** to study how users’ political leanings evolve over time due to social interactions.  
Users are modeled as nodes in a social network, and their opinions are updated iteratively based on **neighbor influence, activity, and connectivity (degree)**.

The model is designed to analyze **polarization, neutrality stability, and the role of network structure** (homophily and asymmetric exposure) in opinion dynamics.

---

## 🎯 Objectives
- To model political opinion evolution using an **influence-weighted averaging rule**
- To study how **network structure** affects polarization
- To observe the behavior of **neutral users** under different connectivity conditions
- To visualize **initial vs updated political leanings** at both user and network levels

---

## 🧠 Core Concept: Influence Metric
### Opinion Update Rule
### Influence-based Opinion Update

Each user updates their political leaning using an influence-weighted average:

L_u_next = ( I_u * L_u + sum( I_v * L_v for v in neighbors_of_u ) ) /
           ( I_u + sum( I_v for v in neighbors_of_u ) )

Influence is computed as:

I_u = activity_u * normalized_degree_u

Where:
- L_u_next : updated political leaning of user u
- L_u      : current political leaning of user u
- neighbors_of_u : set of neighbors of user u
- I_u      : influence of user u
- I_v      : influence of neighbor v


## 🧩 Network Design
The network follows a **canonical asymmetric structure**:

- **Opposition group**: dense internal connectivity  
- **Government group**: dense internal connectivity  
- **Neutral group**: split into two subsets  
  - Neutral-left → connected mainly to Opposition  
  - Neutral-right → connected mainly to Government  

This structure enables the study of **polarization driven by asymmetric exposure**, without changing the influence metric.

---

## 🏷️ Political Leaning Scale
- **0.0 – 0.4** → Opposition  
- **0.4 – 0.6** → Neutral  
- **0.6 – 1.0** → Government  

Initial political leanings are randomly assigned within these ranges to introduce **intra-group diversity**.

---

## 📊 Outputs
The project generates:

1. **User-wise table**
   - User ID
   - Initial political leaning
   - Updated political leaning
   - Activity level
   - Node degree

2. **Network visualizations**
   - Initial political leaning network
   - Updated political leaning network  
   *(same layout for fair comparison)*

3. **Histograms**
   - Distribution of initial vs final political leanings
   - Group-wise and overall analysis

4. **Group-level analysis**
   - Opinion shifts in Opposition, Neutral, and Government groups

---

## 📈 Key Observations
- Dense ideological cores reinforce existing opinions  
- Neutral users polarize only under **asymmetric neighborhood exposure**
- High-degree nodes exhibit **greater opinion stability**
- Polarization arises from **network structure**, not from modifying the influence rule

---

## 🛠️ Technologies Used
- Python 3.x
- NumPy
- NetworkX
- Matplotlib

---

## ▶️ How to Run
```bash
pip install numpy networkx matplotlib
python influence_metric.py
