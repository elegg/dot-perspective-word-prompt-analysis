import pandas as pd
from pingouin import mixed_anova, rm_anova, ttest, chi2_independence

def planned_tests(dpt_df, funnel_df):

    print(funnel_df)

    wide_df = dpt_df.pivot(values="IES", index=["id", "wordPrompt", "soa"], columns="condition" ).reset_index()

    wide_df["congruency_score"] =wide_df["inconsistent"] - wide_df["consistent"]

    m = mixed_anova(dv="congruency_score", between = "wordPrompt", within="soa", data=wide_df, subject="id")

    descriptive_statistics(wide_df)
    print("\n Results of 2x2 ANOVA on Congruency Scores from Dot Perspective Task\n")
    print(m)

    reported_perspective_taking_funnel_analysis( dpt_df, funnel_df)


def reported_perspective_taking_funnel_analysis(dpt_df, funnel_df):
        
        funnel_df = funnel_df[~funnel_df["funnel4"].isna()]
        funnel_df["attention_to_other"] = funnel_df["funnel4"] =="Yes"
        dpt_df = dpt_df.groupby("id")["wordPrompt"].first().reset_index()

        df = funnel_df.join(dpt_df, lsuffix="id" , rsuffix="id")

        persepctive_taking = df[["funnel4", "wordPrompt"]].value_counts().reset_index()

        print("\n### Participants who indicated they took the perspective of the avatar (funnel 4)")
        print(persepctive_taking)

        expected, observed, stats = chi2_independence(persepctive_taking, x='funnel4',
                                                 y='wordPrompt')

        print("\n Chi2 Test on Participants who reported perspective taking in Funnel by Word Prompt\n")
        print(stats)

def descriptive_statistics(df):
      print("Descriptive Statistics for Congruency Scores for Word Prompt")
      print(df.groupby(["wordPrompt"])["congruency_score"].agg(["mean", "std"]))
      print("Descriptive Statistics for Congruency Scores for SOA Prompt")
      print(df.groupby(["soa"])["congruency_score"].agg(["mean", "std"]))