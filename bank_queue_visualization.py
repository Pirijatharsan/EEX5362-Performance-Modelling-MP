# bank_queue_visualization.py
# Generates ONLY 3 graphs + full queue analysis
# Bank of Ceylon – Jaffna Branch (M/M/3)

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import math

# -----------------------------
# Load Dataset
# -----------------------------
df = pd.read_excel('Bank_Queue_Dataset.xlsx')

# Empirical calculations
avg_wait = df['Waiting Time (min)'].mean()
avg_service = df['Service Duration (min)'].mean()
mu = 60 / avg_service   # service rate per counter (customers/hour)

print("=" * 70)
print("BANK OF CEYLON JAFFNA BRANCH - QUEUE ANALYSIS RESULTS")
print("=" * 70)
print(f"Number of observed customers        : {len(df)}")
print(f"Empirical Avg Waiting Time (Wq)     : {avg_wait:.2f} minutes")
print(f"Empirical Avg Service Time          : {avg_service:.2f} minutes")
print(f"Service Rate per counter (mu)       : {mu:.2f} customers/hour\n")

# -----------------------------
# M/M/3 Queue Function
# -----------------------------
def mmc_wq(lam, mu, c=3):
    rho = lam / (c * mu)
    if rho >= 1:
        return float('inf'), rho

    sum_term = sum((lam / mu) ** k / math.factorial(k) for k in range(c))
    last_term = (lam / mu) ** c / (math.factorial(c) * (1 - rho))
    P0 = 1 / (sum_term + last_term)

    Lq = P0 * (lam / mu) ** c * rho / (math.factorial(c) * (1 - rho) ** 2)
    Wq_minutes = (Lq / lam) * 60   # convert hours to minutes

    return Wq_minutes, rho

# -----------------------------
# Scenarios
# -----------------------------
scenarios = {
    "Off-Peak (lambda = 12/hr)": (12, mu),
    "Peak (lambda = 24/hr)": (24, mu),
    "Peak + 10% Downtime": (24, mu * 0.9)
}

print("ANALYTICAL M/M/3 RESULTS")
print("-" * 50)

results = {}

for name, (lam, mu_eff) in scenarios.items():
    wq, rho = mmc_wq(lam, mu_eff)
    results[name] = wq
    print(name)
    print(f"   Utilization rho   : {rho:.3f}")
    print(f"   Avg Waiting Time  : {wq:.2f} minutes\n")

# -----------------------------
# Graph 1: Waiting Time Comparison
# -----------------------------
conditions = ['Off-Peak\n(Model)', 'Peak\n(Model)', 'Downtime\n(Model)', 'Observed\n(Data)']
wq_values = [
    results["Off-Peak (lambda = 12/hr)"],
    results["Peak (lambda = 24/hr)"],
    results["Peak + 10% Downtime"],
    avg_wait
]

plt.figure(figsize=(10, 8))
bars = plt.bar(conditions, wq_values, edgecolor='black')
plt.title('Average Waiting Time Comparison', fontsize=18)
plt.ylabel('Waiting Time (minutes)', fontsize=14)
plt.ylim(0, max(wq_values) + 2)
plt.grid(axis='y', linestyle='--', alpha=0.3)

for bar in bars:
    h = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, h + 0.2,
             f'{h:.2f}', ha='center', fontsize=12, fontweight='bold')

plt.tight_layout()
plt.savefig('Graph1_Waiting_Time_Comparison.png', dpi=300)
plt.show()

# -----------------------------
# Graph 2: Queue Length Impact
# -----------------------------
queue_lengths = [
    results["Peak (lambda = 24/hr)"] / 60 * 24,      # Little’s Law approximation
    results["Peak + 10% Downtime"] / 60 * 24
]

plt.figure(figsize=(10, 6))
bars_h = plt.barh(['No Downtime', 'With 10% Downtime'],
                  queue_lengths, edgecolor='black')
plt.title('Impact of Downtime on Average Queue Length', fontsize=18)
plt.xlabel('Average Queue Length (customers)', fontsize=14)
plt.grid(axis='x', alpha=0.3)

for bar in bars_h:
    w = bar.get_width()
    plt.text(w + 0.05, bar.get_y() + bar.get_height()/2,
             f'{w:.2f}', va='center', fontsize=12, fontweight='bold')

plt.tight_layout()
plt.savefig('Graph2_Queue_Length_Horizontal.png', dpi=300)
plt.show()

# -----------------------------
# Graph 3: Combined Impact
# -----------------------------
labels = ['No Downtime', 'With Downtime']
waiting = [
    results["Peak (lambda = 24/hr)"],
    results["Peak + 10% Downtime"]
]

x = np.arange(len(labels))
width = 0.35

plt.figure(figsize=(11, 7))
plt.bar(x - width/2, waiting, width, label='Waiting Time (min)', edgecolor='black')
plt.bar(x + width/2, queue_lengths, width, label='Queue Length (cust)', edgecolor='black')

plt.title('Combined Impact of Counter Downtime', fontsize=18)
plt.xticks(x, labels, fontsize=14)
plt.ylabel('Value', fontsize=14)
plt.legend()
plt.grid(axis='y', alpha=0.3)

for i in range(len(labels)):
    plt.text(i - width/2, waiting[i] + 0.2, f'{waiting[i]:.2f}', ha='center', fontweight='bold')
    plt.text(i + width/2, queue_lengths[i] + 0.2, f'{queue_lengths[i]:.2f}', ha='center', fontweight='bold')

plt.tight_layout()
plt.savefig('Graph3_Downtime_Grouped_Impact.png', dpi=300)
plt.show()

