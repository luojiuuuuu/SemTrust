import os
from contract_proc.info_add import proc_contract

class Contract():
    def __init__(self, contract_name: str, contractast_name: str):
        
        self.ques1_tokens=0
        self.an1_tokens=0
        self.ques2_tokens=0
        self.an2_tokens=0

        self.code_str = proc_contract(contract_name, contractast_name)
        
        self.auxiliary_file = ""

    def parse_call_graph(self):
        pass

    def parse_data_graph(self):
        pass

    def candidate_functions(self):
        pass