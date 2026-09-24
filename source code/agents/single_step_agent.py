
from colorama import Fore
from agents.agent_parser import AgentOutputParser
from agents.base_agent import BaseAgent
from gymnasium import Env
from gymnasium.core import ObsType, ActType
from langchain.prompts import (
    ChatPromptTemplate,
    FewShotChatMessagePromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
)
from langchain.schema import SystemMessage  

#from agents.detect_prompt import EXAMPLE_PROMPT, SINGLE_STEP_SYSTEM_PROMPT, ACT_PROMPT
from agents.detect_prompt_level import EXAMPLE_PROMPT, SINGLE_STEP_SYSTEM_PROMPT, ACT_PROMPT, JUDGE_PROMPT
from agents.utils import load_llm_agent, truncate_scratchpad, load_tokenizer
from contract import Contract
from vulnerability import load_vulnerabilities_from_files
from example import load_examples_from_files

import tiktoken

class SingleStepAgent(BaseAgent):
    def __init__(self, args):
        super().__init__(args)
        assert args.agent_type in ["direct", "react", "react_reflection"]
        self.chat_model = load_llm_agent(args.model_provider, args.temperature)
        self.model_name = args.model_name
        self.tokenizer = load_tokenizer(model_name=args.model_name)
        self.action_parser = AgentOutputParser()
        self.vul_list = load_vulnerabilities_from_files(filename=args.vul_filename)
        self.exa_list = load_examples_from_files(filename=args.exa_filename)
        self.chat_model1 = load_llm_agent(args.model_provider, args.temperature)

    def create_agent_prompt(self, contract: Contract):
        vul_string = "\n".join([f"> {vul.name}: {vul.detection}" for vul in self.vul_list])
        #vultype_string = "\n".join([f"> {vul.name}" for vul in self.vul_list])
        #print(vultype_string)

        chat_prompt_template = ChatPromptTemplate.from_messages(
            [
                SystemMessagePromptTemplate(prompt=SINGLE_STEP_SYSTEM_PROMPT),
                # FewShotChatMessagePromptTemplate(example_prompt=EXAMPLE_PROMPT, examples=vul.examples),
                FewShotChatMessagePromptTemplate(example_prompt=EXAMPLE_PROMPT, examples=self.exa_list),
                HumanMessagePromptTemplate(prompt=ACT_PROMPT),
            ]
        )

        message = chat_prompt_template.format_prompt(vulnerabilities_str=vul_string, contract=contract.code_str).to_messages()
        
        #print(Fore.CYAN + f"Prompt: {message[-1].content}" + Fore.RESET, end="\n\n")
        messages = ""
        for i in range(len(message)):
            messages = messages + message[i].content

        #gpt tokenizer
        #enc = tiktoken.get_encoding("cl100k_base")
        #tokens = enc.encode(messages)
        #print(tokens)
        #print(len(tokens))

        #llama3 tokenizer
        #print("look here!!!!!")
        #print(self.tokenizer.encode(messages))
        #print(len(self.tokenizer.encode(messages)))
        #tokens = len(self.tokenizer.encode(messages))
        tokens = self.tokenizer.encode(messages)

        contract.ques1_tokens = len(tokens)

        #if(len(tokens)>8000):
        if(len(tokens)>128000):
            message = "Please output: The contract is too long to analyze."

        # print(Fore.CYAN + f"Prompt: {messages.encode('gbk','ignore').decode('gbk')}" + Fore.RESET, end="\n\n")
  
        return message
    
    def create_judge_prompt(self, contract: Contract, vul_list):
        vul_string = "\n".join([f"> {vul.name}: {vul.detection}" for vul in self.vul_list])
        #vultype_string = "\n".join([f"> {vul.name}" for vul in self.vul_list])
        #print(vultype_string)

        chat_prompt_template = ChatPromptTemplate.from_messages(
            [
                #SystemMessagePromptTemplate(prompt=JUDGE_PROMPT)
                HumanMessagePromptTemplate(prompt=JUDGE_PROMPT)
            ]
        )

        message = chat_prompt_template.format_prompt(vulnerabilities_str=vul_string, contract=contract.code_str, vulnerabilities_det=vul_list).to_messages()
        
        #print(Fore.CYAN + f"Prompt: {message[-1].content}" + Fore.RESET, end="\n\n")
        messages = ""
        for i in range(len(message)):
            messages = messages + message[i].content

        tokens = self.tokenizer.encode(messages)
        contract.ques2_tokens = len(tokens)

        # print(Fore.CYAN + f"Prompt: {messages.encode('gbk','ignore').decode('gbk')}" + Fore.RESET, end="\n\n")

        return message

    def select_action(self, contract: Contract):

        tools = [
            {
                "type": "function",
                "function": {
                    "name": "normalized_output",
                    "description": "list the vulnerabilities in a given contract, their location and the process of their analysis",
                    "parameters":{           
                        "type": "object",
                        "properties": {
                            "vul": {
                                "type": "string",
                                "description": "place the vulnerability types after the corresponding vulnerability levels. For example, '[S]Unprotected SELFDESTRUCT Instruction'.",
                            },
                            "vul_location": {
                                "type": "string",
                                "description": "the location of the vulnerability, specifically the contract name - function name - vulnerability line. For example, 'contract SuicideEasily - function suicideSelf - selfdestruct(_Beneficiary)'",
                            },
                            "vul_analysis": {
                                "type": "string",
                                "description": "vulnerability analysis process",
                            },
                        },
                        "required": ["vulnerability", "vulnerability_location", "vulnerability_analysis"],
                    },
                },
            }
        ]
        chat_model_with_tools = self.chat_model.bind(tools=tools)
        #new chat model
        chat_model_with_tools1 = self.chat_model1.bind(tools=tools)


        # chat_model_with_tools = self.chat_model.bind(
        #     functions=[
        #         {
        #             "name": "normalized_output",
        #             "description": "list the vulnerabilities in a given contract, their location and the process of their analysis",
        #             "parameters":{           
        #                 "type": "object",
        #                 "properties": {
        #                     "vul": {
        #                         "type": "string",
        #                         "description": "place the vulnerability types after the corresponding vulnerability levels, starting with '#'. For example, '#[S]Unprotected SELFDESTRUCT Instruction'.",
        #                     },
        #                     "vul_location": {
        #                         "type": "string",
        #                         "description": "the location of the vulnerability, specifically the contract name - function name - vulnerability line. For example, 'contract SuicideEasily - function suicideSelf - selfdestruct(_Beneficiary)'",
        #                     },
        #                     "vul_analysis": {
        #                         "type": "string",
        #                         "description": "vulnerability analysis process",
        #                     },
        #                 },
        #                 "required": ["vulnerability", "vulnerability_location", "vulnerability_analysis"],
        #             },
        #         }
        #     ],
        #     function_call = "auto"
        # )

        # think
        #think_response = self.chat_model(self.create_agent_prompt(contract=contract)).content
        
        judge=False

        #think_response = self.chat_model.invoke(self.create_agent_prompt(contract=contract))
        think_response = chat_model_with_tools.invoke(self.create_agent_prompt(contract=contract))
        #print(think_response.content)
        if(think_response.content=="The contract is too long to analyze." or len(str(think_response.content))>0):
            results="The contract is too long to analyze."
            print(Fore.GREEN + f"Think: {results}" + Fore.RESET, end="\n\n")
        else:
            import json
            results=[]
            vul_list=''
            for i in range(len(think_response.additional_kwargs['tool_calls'])):
                vul=json.loads(think_response.additional_kwargs['tool_calls'][i]['function']['arguments'])
                results.append(vul['vul'])
                vul_list=vul_list+vul['vul']+"\n"
                if('vul_location' in vul):
                    vul_list=vul_list+'Location: '+vul['vul_location']+'\n'
                if('vul_analysis' in vul):
                    vul_list=vul_list+'Analysis: '+vul['vul_analysis']+'\n\n'                  
                #vul_list=vul_list+vul['vul']+"\n"+'Location: '+vul['vul_location']+'\n'+'Analysis: '+vul['vul_analysis']+'\n\n'
            # print(Fore.GREEN + f"Think: {vul_list}" + Fore.RESET, end="\n\n")
            judge=True

        contract.an1_tokens = len(self.tokenizer.encode(vul_list))
        
        #print(Fore.GREEN + f"Think: {vul_list}" + Fore.RESET, end="\n\n")

        #if(str(type(self.chat_model.invoke(self.create_agent_prompt(contract=contract))))=="<class 'str'>"):
        #    think_response = self.chat_model.invoke(self.create_agent_prompt(contract=contract))
        #else:
        #    think_response = self.chat_model.invoke(self.create_agent_prompt(contract=contract)).content
        #if(str(type(think_response))!="<class 'str'>"):
        #    think_response = think_response.content
        #think_response = self.chat_model.invoke(self.create_agent_prompt(contract=contract)).content
        #print(Fore.GREEN + f"Think: {think_response}" + Fore.RESET, end="\n\n")

        #action_response = self.action_parser.parse(think_response)

        #if(not judge):
        if(judge):
            judge_response = chat_model_with_tools1.invoke(self.create_judge_prompt(contract=contract, vul_list=vul_list))
            #judge_response = self.chat_model1.invoke(self.create_judge_prompt(contract=contract, vul_list=vul_list))
            import json
            judge_results=[]
            judge_vul_list=''
            for i in range(len(judge_response.additional_kwargs['tool_calls'])):
                vul=json.loads(judge_response.additional_kwargs['tool_calls'][i]['function']['arguments'])
                if('vul' in vul):
                    #print(vul)
                    if(('vul_location' in vul and vul['vul_location']=='N/A') and ('vul_analysis' in vul and vul['vul_analysis']=='N/A')):
                        continue
                    judge_results.append(vul['vul'])
                    #judge_vul_list=vul_list+vul['vul']+"\n"
                    judge_vul_list=judge_vul_list+vul['vul']+"\n"
                    if('vul_location' in vul):
                        judge_vul_list=judge_vul_list+'Location: '+vul['vul_location']+'\n'
                    if('vul_analysis' in vul):
                        judge_vul_list=judge_vul_list+'Analysis: '+vul['vul_analysis']+'\n\n'                  
                    #vul_list=vul_list+vul['vul']+"\n"+'Location: '+vul['vul_location']+'\n'+'Analysis: '+vul['vul_analysis']+'\n\n'
            # print(Fore.GREEN + f"Second Think: {judge_vul_list}" + Fore.RESET, end="\n\n")
            
            print(Fore.GREEN + f"The possible vulnerabilities in the contract with their information are as follows: \n{judge_vul_list}" + Fore.RESET, end="\n")
            #print(judge_results)

            contract.an2_tokens = len(self.tokenizer.encode(judge_vul_list))

            return judge_results

        #action_response = results
        #action_response = judge_results
        return results
     

    def run(self, target_code: Contract):
        # call select_action once for single step agent (baseline method in existing paper), and multiple times (i.e., a loop) for multi-step agent
        
        #print("run")

        response = self.select_action(target_code)

        #print("response")

        #print(Fore.RED + f"LLM Response: {response}" + Fore.RESET, end="\n\n")
        return response

    def learn(self):
        # in context learn: update context/examples
        pass
