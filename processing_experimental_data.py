import json
import pandas as pd
import numpy as np
import glob
import os
import uuid

#from extracting_consent_funnel_data import FullDataExtraction

#folder ="/Users/ed/Documents/jatos_results_files_20250722052002"#"/Volumes/Untitled/dpt/jatos_results_20250518195347"
folder = "/Users/ed/Documents/jatos_results_20250723093729"
template = "/**/*/dpt-log.json"
TEXT_FILE = "*/*.txt"

MAX_RT = 2000

FILE = "/Users/ed/dot-perspective-prompt-experiment/dpt_responses.csv"


class ExperimentDataHandling:
    def __init__(self, experiment_file, max_rt, logging =True ):
        self.df  = pd.read_csv(experiment_file)
        self.logging = logging
        self.max_rt = max_rt
       
    def extractData(self):
        self.filterWordPromptErrors()
        self.createCorrectItemColumn()
        self.filterLongRTs()
        self.create_accuracy_df_by_participant()
        self.create_rt_df_by_participant()
        self.removeAccuracyOutliers()
        self._calculateIES()
        self.filterIESOutliers()
        self.final_data_information()
        return self.full_df
    
 
    def final_data_information(self):
        particpant_prompts = self.full_df.groupby("id")["wordPrompt"].first()

        print("\n### Participants per condition in data set for analysis: ")
        print(particpant_prompts.value_counts())
        

    def createCorrectItemColumn(self):
        """
        Create column for correct items
        Note: because you only include matching trials the correct response will always be ArrowUp

        """
        self.df["correct"] = self.df["response"]=="ArrowUp"


    def create_rt_df_by_participant(self):
        df = self.df[self.df["correct"]]
        self.rt_df = df\
                .groupby(["id","soa", "wordPrompt", "condition"])\
                .agg(median_rt=("rt", "median")).reset_index()


    def create_accuracy_df_by_participant(self):
        self.accuracy_df = self.df\
                                .groupby(["id","soa", "condition", "wordPrompt"])\
                                .agg(accuracy = ("correct", "mean")).reset_index()


    def _getAccuracyOutliers(self):

        grouped = self.df.groupby("id").agg(accuracy = ("correct", "mean")).reset_index()
        mean = grouped["accuracy"].mean()
        std = grouped["accuracy"].std()

        ids = grouped[grouped["accuracy"] <mean-(3*std)]

        return ids["id"].values.astype(str)


    
    def _getRTOutliers(self):

        grouped = self.df.groupby("id").agg(rt = ("correct", "mean")).reset_index()
        mean = grouped["rt"].mean()
        std = grouped["rt"].std()

        ids = grouped[np.logical_or(grouped["rt"] <mean-(3*std), grouped["rt"] > mean+(3*std))]

        return ids["id"].values.astype(str)

    def _getIESOutliers(self):

        grouped = self.full_df.groupby("id").agg(IES= ("IES", "mean")).reset_index()
        mean = grouped["IES"].mean()
        std = grouped["IES"].std()

        ids = grouped[np.logical_or(grouped["IES"] <mean-(3*std), grouped["IES"] >mean+(3*std)) ]

        return ids["id"].values.astype(str)

    def filterIESOutliers(self):
        outliers = self._getIESOutliers()
        
        if self.logging:
            print(f"""\n### Participants removed for having an IES that was 3SD from mean: {len(outliers)}\n  
            """
            )


    def _calculateIES(self):

        full_df = pd.merge(self.rt_df, self.accuracy_df, on=["id", "soa", "wordPrompt","condition"])

        full_df["IES"] = (full_df["median_rt"] / full_df["accuracy"])
        self.full_df = full_df
        return full_df

    def removeAccuracyOutliers(self):
        outliers =  self._getAccuracyOutliers()

        if self.logging:
            print(f"### Participants removed because they were 3SD from mean accuracy: {len(outliers)}")
        self.accuracy_df = self.accuracy_df[~self.accuracy_df["id"].isin(outliers)]
        self.rt_df = self.rt_df[~self.rt_df["id"].isin(outliers)]

    def _removeRTOutliers(self):
        outliers =  self._getRTOutliers()
        self.accuracy_df = self.accuracy_df[~self.accuracy_df["id"].isin(outliers)]
        self.rt_df = self.rt_df[~self.rt_df["id"].isin(outliers)]

        
    def filterWordPromptErrors(self):
        # filter where a wordPrompt was erroneous
        error = self.df[~np.logical_or(self.df["wordPrompt"] == "YOU", self.df["wordPrompt"] == "NOW") ]

        error_ids = error["id"].unique()
        if self.logging:
            print(
                f"\n### Participants removed for technical error resulting in an incorrect word prompt: {len(error_ids)}\n"
                )

        self.df= self.df[~self.df["id"].isin(error["id"].unique())]
        

    def filterLongRTs(self):
        # filter where rts are longer than 2000ms
        selected_rts = self.df["rt"] <self.max_rt

        if self.logging:
            print(
            f"""\n### Trials removed because of time out. \n
                Total Number: {selected_rts.count()-selected_rts.sum()}\n
                Percentage: {((selected_rts.count()-selected_rts.sum())/selected_rts.count())*100}% 
                           """)

        self.df = self.df[selected_rts]



