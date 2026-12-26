import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
labels = ["Original\norder", "Random\n(mean of 100)", "LLM-assisted\n(mean of 5)",
          "Total\ncoverage", "Additional\ncoverage"]
values = [0.540, 0.557, 0.548, 0.538, 0.655]   # from the evaluation output
colours = ["#9AA5B1", "#9AA5B1", "#2F6EB5", "#2E8B57", "#2E8B57"]

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar(labels, values, color=colours, width=0.6)
ax.errorbar([2], [0.548], yerr=[[0.548 - 0.524], [0.574 - 0.548]], fmt="none",
            ecolor="black", capsize=6)
for i, v in enumerate(values):
    ax.text(i, v + (0.03 if i == 2 else 0.006), f"{v:.3f}", ha="center", fontsize=11)
ax.set_ylim(0.4, 0.7)
ax.set_ylabel("APFD (higher is better)")
ax.set_title("APFD by ordering (30 tests, 14 seeded faults)")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "apfd_chart_v2.png"), dpi=200)
print("Saved apfd_chart_v2.png")