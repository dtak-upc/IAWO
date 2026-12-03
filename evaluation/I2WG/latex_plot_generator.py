import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Use LaTeX rendering
plt.rcParams.update({
    "text.usetex": True,
    "font.family": "serif",
    "text.latex.preamble": r"\usepackage{amsmath}",
    "font.size": 13,
    "axes.labelsize": 11,
    "axes.titlesize": 12,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 12,
})

intent_key = 'Intent specification'
data_key = "Dataset complexity"

data_levels= ["Num. feat", "Num. feat\nMissings", "Num. feat\nMissings\nCat. feat"]
intent_levels = ["Regression", "Regression\nMinMaxScaler", "Regression\nMinMaxScaler\nSVR"]

df = pd.DataFrame({
    intent_key: [intent_levels[0], intent_levels[0], intent_levels[0] ,
                    intent_levels[1], intent_levels[1], intent_levels[1],
                    intent_levels[2],intent_levels[2], intent_levels[2]],

    data_key: data_levels * 3,

    'Total plans': [265,    1580,   8587, 
                    53,     308,    1995,
                    1,      6,      40],
    'Mean plan length': [6.811320755,       8.82025316455696,   11.7872365203214,
                         5.94339622641509,  7.96103896103896,   10.9959899749373,
                         7,                 9,                  12]
})

# Define ordinal ordering
order_1 = intent_levels
order_2 = data_levels

# Create matrices
heatmap_1 = df.pivot(
    index= intent_key,
    columns=data_key,
    values='Total plans'
).reindex(index=order_1, columns=order_2)

heatmap_2 = df.pivot(
    index=intent_key,
    columns=data_key,
    values='Mean plan length'
).reindex(index=order_1, columns=order_2)


# Define heatmap configurations
metrics = [
    (heatmap_1, 'Total plans', "YlGnBu", "heatmap_total_plans.pgf"),
    (heatmap_2, 'Mean plan length', "YlOrRd", "heatmap_mean_length.pgf")
]

for data, title, cmap, pgf_file in metrics:

    fig, ax = plt.subplots(figsize=(5, 4))

    sns.heatmap(
        data,
        annot=True,
        fmt=".2f",
        cmap=cmap,
        linewidths=0.8,
        linecolor="white",
        square=True,
        cbar_kws={"shrink": 0.8},
        annot_kws={"size": 12},
        ax=ax
    )

    ax.set_title(title, pad=12)
    ax.set_xlabel(data_key)
    ax.set_ylabel(intent_key)

    # X-axis labels: horizontal
    ax.tick_params(axis='x', labelrotation=0)

    # Y-axis labels
    for label in ax.get_yticklabels():
        label.set_rotation(0)
        label.set_horizontalalignment("right")
        label.set_verticalalignment("center")
        label.set_multialignment("right")

    ax.tick_params(axis='y', pad=8)
    ax.tick_params(axis="both", length=0)

    fig.tight_layout()

    # Save individual PGF file
    fig.savefig(
        pgf_file,
        format="pgf",
        bbox_inches="tight"
    )

    # Update image paths in PGF file
    with open(pgf_file, "r") as f:
        content = f.read()

    image_name = pgf_file.replace(".pgf", "")

    content = content.replace(
        f"{{{image_name}-img0.png}}",
        f"{{graphics/{image_name}-img0.png}}"
    )

    with open(pgf_file, "w") as f:
        f.write(content)

    plt.show()
