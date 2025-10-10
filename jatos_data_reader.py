import json
import pandas as pd
import numpy as np
import glob
import os
import uuid


"""

Script containing the classes used to extract data from the exported JATOS files

"""

folder = "/Users/ed/Documents/jatos_results_20250723093729"
template = "/**/*/dpt-log.json"
TEXT_FILE = "*/*.txt"

PARTICIPANT_RESULT_TEMPLATE = "/**/study_result*/"

class IHandler:

    """
    Interface intended to be used to handle the different .txt files stored by JATOS 

    Allows chain of responsibility pattern by passing the file to the next handler \
        if it cannot be handled by the current handler
    
    """


    def __init__(self):
        self.next = None

    def set_next(self, handler):

        if self.next == None:
            self.next = handler
        else:
            self.next.set_next(handler)

    def handle(self, txt):
        pass


class FunnelDataHandler(IHandler):

    """
    Concrete Handler for the data for the funnel responses outputs

    Only handles files if the contain the information expected from the funnelled response (e.g. has at least a funnel1 response)


    
    """

    def __init__(self):
        super().__init__()

    def handle(self, json):
        if json.get("funnel1"):
            return {"funnel":json}

        elif self.next:
            return self.next.handle(json)
        
        return "UNHANDLED"


class ConsentDataHandler(IHandler):
    """
    
    Concrete handler for the Consent Form Data stored in JATOS

    Note: this also checks whether the participant specified there gender as male or female \
        because we only had male/female avatars and so could not provide an avatar that matched \
        a different gender identity
    
    """

    def __init__(self):
        super().__init__()

    def handle(self, json):

        if json.get("final-agree-check"):
            return {"consent":{"avatarRequirement": True if json.get("gender") =="Male" or json.get("gender") =="Female" else False}}

        elif self.next:
            self.next.handle(json)

        return "UNHANDLED"

class ExperimentDataHandler:

    """

    Class for handling data stored from the main experiment which was stored in json files
    
    
    """



    def __init__(self, folder, file_template):
        self.folder = folder
        self.file_template = file_template
        self.df  = pd.DataFrame()

    def extractData(self):
        return self.generateSingleParticipantDF()
    
    def generateSingleParticipantDF(self):

        #file = glob.glob(self.folder+"/"+self.file_template)
        #print(self.folder+"/"+self.file_template)
        if self.folder:

            """
            Method creates a dataframe of matching test trials from the raw json files exported by JATOS.
            Note: only these (matching trials in the test blocks) trials were analysed in Bukowski and previous studies 
            """

            print(self.folder)

            with open(self.folder[0], ) as f:
                try:
                    json_data=  json.load(f)
                    matching = []
            
                    for row in json_data["trials"]:

                        if row["type"]=="match" and  row["category"]=="test" and row["block"] !="practice":

                            ## note we incorrectly flipped the names of the dot locations
                            condition = "consistent" if row["dots"][0]["side"] != row["avatarDirection"] else "inconsistent"
                            row.update({"condition":condition, "id":str(id)})
                            
                            matching.append(row)

                    return  pd.DataFrame(matching)
                
                except:
                    pass


class JATOS_DPT_TO_CSV_PIPELINE:

    """

    Class used to extract the data files from JATOS into two CSVs one for the funnelled responses \
    and one for the experimental data.

    These two files are connected using a randomly generated uuid allowing the output dataset to be made \
    publically available without revealing identifying information such as PROLIFIC_ID codes
    
    """




    def __init__(self, folder, text_file_template, experiment_file_template):

        self.folder =folder
        self.experiment_file_template = experiment_file_template
        self.text_file_template = text_file_template
        self.participant_folders = []

    def set_participant_folders(self):
        self.participant_folders = os.listdir(folder)

    def create_uuid(self):
        return str(uuid.uuid4())
    
    def get_text_files(self, folder):
        search_string = self.folder+"/"+folder+"/"+ self.text_file_template
        return glob.glob(search_string)
    

    def get_experiment_json_files(self, folder):

        if folder:
            search_string = self.folder+"/"+folder+"/"+ self.experiment_file_template
            print(search_string)
            return glob.glob(search_string)
        return None
    
    def extract_text_data(self, folder):

        files = self.get_text_files(folder)

        hf = FunnelDataHandler()
        hc = ConsentDataHandler()
        hf.set_next(hc)

        d = {}

        

        for file in files:
            try:
               with open(file) as f:
                    j = json.loads(f.read())                    
                    res =  hf.handle(j)

               if not res =="UNHANDLED":
                   d.update(res)

            except:
                print("Could not convert file to JSON")



        if d.get("consent") and d.get("funnel"):
            return d
        
        return "UNHANDLED"
    

    def handle(self):
        self.set_participant_folders()

        funnel_d = []

        experiment_data = pd.DataFrame()

        missing_avatar_requirement = 0

        for folder in self.participant_folders:
            id = self.create_uuid()
            text_data = self.extract_text_data(folder)

            if text_data == "UNHANDLED":
                continue
            if not text_data["consent"].get("avatarRequirement"):
                missing_avatar_requirement+=1
                continue

            funnels = text_data["funnel"]
            funnels["id"]= id

            exp_data = self.extract_experiment_data(self.get_experiment_json_files(folder))

            if len(exp_data):
                    exp_data["id"] = id
                    experiment_data = pd.concat([experiment_data,exp_data])

                    funnel_d.append(funnels)

        funnel_df = pd.DataFrame(funnel_d)

        funnel_df.to_csv("funnel_responses.csv")
        experiment_data.to_csv("dpt_responses.csv")

        print(f"Participants removed for missing avatar requirement: {missing_avatar_requirement}")
        return (funnel_df, experiment_data)
    
    def extract_experiment_data(self, folder):
        j = ExperimentDataHandler(folder, self.experiment_file_template)
        return j.extractData()


if __name__=="__main__":

    
    
    jdp = JATOS_DPT_TO_CSV_PIPELINE(folder, "*/data.txt", "*/**/dpt-log.json")
    jdp.handle()

