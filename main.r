library(afex)
library(effectsize)
library(emmeans)
EXPERIMENT_DATA = "/Users/ed/dot-perspective-prompt-experiment/processed_dpt_data.csv"

df = read.csv(EXPERIMENT_DATA)

model = aov_ez(
  id="id",
  dv="IES",
  between="wordPrompt",
  within=c("soa", "condition"),
  data=df,
  check_contrasts=TRUE,  
  type=3, 
  print_formula=TRUE,
)

"2(wordPrompt)*2(soa)*2(condition) Anova "
model


"Descriptives"
model.tables(model, "means", se = TRUE)