

These scripts contain the methods used to:

1. Extract data from the raw files exported from JATOS and store those meeting the demographic criteria in a csv
["jatos_data_reader.py"] 

2. Methods for cleaning RT and accuracy data (including excluding outliers)
["processing_experimental_data.py]

3. Methods for conducting planned analyses
["planned_analysis.py]

4. Methods for conducting exploratory analysis
["main.r]

Note:
The raw data from JATOS contains potentially personally identifiable information and has not been made publically available
To enhance reproducibility the two ouput files of step 1 have been made available using generated ids for each participant.

The main.py script provides a workflow that runs steps 2 and 3. 
