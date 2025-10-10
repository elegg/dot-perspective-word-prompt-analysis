import seaborn as sns
import pandas as pd
import matplotlib.pyplot as plt

file = "processed_dpt_data.csv"

df = pd.read_csv(file)
sns.set_theme(rc={'figure.figsize':(40, 10)})
sns.set_style("white")

g = sns.catplot(
    data=df,
    x="soa",
    hue="condition",
    y="IES",
    col="wordPrompt",
    kind="box",
    height=4,
    aspect=.6,
    linewidth = 0.8,
    palette=["#039051", "#f3bd29"],
     width=0.6,
     legend = True,
     legend_out=True,
     fliersize=1,
     sharey=True,
 
)
#g.tight_layout()

# remove internal axis marks
for i, ax in enumerate(g.axes.flat):
        ax.tick_params(left=i==0)
        sns.despine(left=i==1, ax=ax, bottom = True)

# Title for Word Prompt conditions
g.set_titles('Word Prompt: {col_name}', weight='bold')

# Handle Axes titles
g.set(xlabel = "Stimulus Onset Asynchrony",
      xticklabels=["0ms", "300ms"],
      ylabel="Inverse Efficiency Score",
        )


g.set_ylabels("Inverse Efficiency Score", weight='bold')
g.set_xlabels("Stimulus Onset\nAsynchrony", weight='bold')
# Handle legend 
for t in g._legend.texts:
        t.set_text(t._text[0].upper()+t._text[1:])

g._legend.set_title("Condition")
#plt.rcParams["figure.figsize"] = (30, 8)
plt.savefig('figure_3.eps', format='eps', dpi=2400)
plt.savefig('figure_3.jpg', format='jpg', dpi=600)

plt.show()

