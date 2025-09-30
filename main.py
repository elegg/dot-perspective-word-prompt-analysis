import pandas as pd
from planned_analysis import planned_tests

from processing_experimental_data import ExperimentDataHandling

from exploratory_analyses import  perspective_taking_participants

MAX_RT = 2000

# Note these raw data are not publically available.
FOLDER ="/Users/ed/Documents/jatos_results_files_20250722052002"
TEMPLATE = "/**/*/dpt-log.json"

FUNNEL_FILE = "funnel_responses.csv"
EXPERIMENT_FILE = "dpt_responses.csv"

if __name__ =="__main__":
    
    funnel_data = pd.read_csv(FUNNEL_FILE)

    dpt_data = ExperimentDataHandling(EXPERIMENT_FILE, MAX_RT).extractData()

    # Save a version of the processed data -- this is needed to run the exploratory analysis in R
    dpt_data.to_csv("processed_dpt_data.csv")

    planned_tests(dpt_data, funnel_data)
