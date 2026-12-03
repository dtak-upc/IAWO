import pandas as pd
import ast
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import json


TYPE = "transformer"

with open("./evaluation/auto_population/sklearn_miner_sampled.json") as f:
    miner = json.load(f)

print(miner["MiniBatchKMeans"]["estimator_type"])

# Read CSV
df = pd.read_csv("./evaluation/auto_population/metrics_dag.csv")

df_latex_a = df[["component", "TP", "FN", "FP", "Precision", "Recall"]]

df2 = pd.read_csv("./evaluation/auto_population/metrics_llm_.csv")

df_latex_b = df2[["component", "TP", "FN", "FP", "Precision", "Recall"]]

df_latex = pd.merge(df_latex_a, df_latex_b, on="component", how="inner", suffixes=("(RAG)", ""))


qualiry_metric = "Precision"
#qualiry_metric = "Recall"

def get_group(component):
    return miner.get(component, "simpleimputer")["estimator_type"]

df_latex_grouped = df.groupby(df["component"].map(get_group))
df_latex_b_grouped = df2.groupby(df["component"].map(get_group))

#Convert groupby objects into dictionaries
groups_a_dict = {
    name: group
    for name, group in df_latex_grouped
}
groups_b_dict = {
    name: group
    for name, group in df_latex_b_grouped
}

# Match groups by their names
common_groups = sorted(set(groups_a_dict) & set(groups_b_dict))

data = []
positions = []
labels = []

for i, name in enumerate(common_groups):
    group_a = groups_a_dict[name]
    group_b = groups_b_dict[name]

    data.extend([
        group_b[qualiry_metric],
        group_a[qualiry_metric]
    ])

    positions.extend([i * 3 + 1, i * 3 + 2])
    labels.append(str(name))

# Plot
# Use LaTeX rendering
plt.rcParams.update({
    "text.usetex": True,
    "font.family": "serif",
    "font.size": 22,
    "axes.labelsize": 22,
     "axes.titlesize": 23,
     "xtick.labelsize": 21,
     "ytick.labelsize": 21,
})

fig, ax = plt.subplots(figsize=(10, 5))

bp = ax.boxplot(
    data,
    positions=positions,
    widths=0.7,
    patch_artist=True
)

# Alternate colors
colors = ["lightgrey", "dimgray"] * len(labels)

for box, color in zip(bp["boxes"], colors):
    box.set_facecolor(color)

ax.set_xticks([i * 3 + 1.5 for i in range(len(labels))])
ax.set_xticklabels(labels)

ax.set_ylim(0.4, 1.05)
ax.set_ylabel("Precision")

ax.legend(handles=[
    Patch(facecolor="lightgrey", label="Without RAG"),
    Patch(facecolor="dimgray", label="With RAG")
])

# Clean academic style
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(axis="x", linestyle="--", alpha=0.4)
ax.set_axisbelow(True)


plt.tight_layout()
plt.savefig(f"boxplot_{qualiry_metric}.pgf", bbox_inches="tight")
plt.show()


# Convert to LaTeX
latex = df_latex[["component", "TP", "TP(RAG)", "FN", "FN(RAG)", "FP", "FP(RAG)", "Precision", "Precision(RAG)", "Recall", "Recall(RAG)"]].to_latex(
    index=False,
    escape=True,
    caption="My table caption",
    label="tab:mytable",
    float_format="%.2f"
)

print(latex)

prec = df['TP'].sum()/(df['TP'].sum()+df['FN'].sum())
rec = df['TP'].sum()/(df['TP'].sum()+df['FP'].sum())
prec2 = df2['TP'].sum()/(df2['TP'].sum()+df2['FN'].sum())
rec2 = df2['TP'].sum()/(df2['TP'].sum()+df2['FP'].sum())

print(f""" \\textbf{{Total}} & 
\\textbf{{{df['TP'].sum()}}} & \\textbf{{{df2['TP'].sum()}}} 
& \\textbf{{{df['FN'].sum()}}} & \\textbf{{{df2['FN'].sum()}}} 
& \\textbf{{{df2['FP'].sum()}}} & \\textbf{{{df2['FP'].sum()}}} 
&  \\textbf{{{prec2:.2f}}} & \\textbf{{{prec:.2f}}}
& \\textbf{{{rec2:.2f}}} & \\textbf{{{rec:.2f}}}\\
""")

metric = 'FN'
shapes_count = {}
FN = df2[metric].sum()
for row in df.itertuples():
    shapes = ast.literal_eval(row.FN_shapes)
    for shape in shapes:
        shape_clean = shape.split("/")[-1]
        if shape_clean in shapes_count:
            shapes_count[shape_clean] += 1/FN
        else:
            shapes_count[shape_clean] = 1/FN

top_counts = dict(sorted(
    shapes_count.items(),
    key=lambda x: x[1],
    reverse=True
))


index = 0
values = list(top_counts.values())
value = values[0]
while value >= 0.04 and index < len(values):
    value = values[index]
    index += 1


top_counts = dict(list(top_counts.items())[:index-1])

print(top_counts)

print("Shapes", shapes_count)

rename = {
    "exactlyOneLabelPropertyShape": "1 label",
    "minOneLabelPropertyShape": r"$\geq$1 labels",
    "isScaledPropertyShape": "Scaled data",
    "model": "Model",
    "isNumericDatatypePropertyShape": "Numeric data",
    "noMissingValuesPropertyShape": "No missings",
    "isCategoricalOrNumericPropertyShape": "Cat. or num.",
    "containsMissingPropertyShape": "With missings",
    "minOneComponentPropertyShape": r"$\geq$1 features",
    "isArrayShape": "Array type"
}

fig, ax = plt.subplots(figsize=(7, 4))

ax.barh(
    list(top_counts.keys()),
    list(top_counts.values()),
    color="dimgray",
    edgecolor="black",
    linewidth=0.5
)

ax.set_yticks(range(len(top_counts)))
ax.set_yticklabels([rename.get(k, k) for k in top_counts.keys()])

ax.set_ylabel("Data characteristic")
ax.set_xlabel(f"Share of total {metric}")
#ax.set_title(f"Most common data characteristics classified as {metric}")

ax.invert_yaxis()

# Clean academic style
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(axis="x", linestyle="--", alpha=0.4)
ax.set_axisbelow(True)

plt.tight_layout()

# Export as LaTeX-compatible PGF
plt.savefig(f"{metric}.pgf", bbox_inches="tight")

plt.show()

df_sorted = df.sort_values(by=metric, ascending=False)

print(df_sorted[["component", metric]])
