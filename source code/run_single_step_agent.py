import argparse
from contract import Contract

from dotenv import load_dotenv

from agents.single_step_agent import SingleStepAgent

import tiktoken

import datetime


load_dotenv(".env")


def get_args():
    args = argparse.ArgumentParser(description="single_step_agent")
    args.add_argument("--model_provider", default="openai", type=str, help="{openai, azure_openai, llama, groq_llama, qianwen, claude, ollama}")
    args.add_argument("--model_name", default="deepseek-chat", type=str, help="{gpt35-turbo, gpt-4-turbo, deepseek-chat, deepseek-reasoner}")
    args.add_argument("--agent_type", default="react", type=str, help="{direct, react, react_reflection}")
    args.add_argument("--mode", default="chat", type=str, help="{chat, completion}")
    args.add_argument("--temperature", default=0, type=float, help="temperature")
    args.add_argument("--max_tokens", default=2000, type=int, help="max_tokens")
    args.add_argument("--stop_token", default=None, type=list, help="stop_token")
    args.add_argument("--vul_filename", default="vulnerabilities.yaml", type=str, help="vulnerabilities filename")
    args.add_argument("--exa_filename", default="examples.yaml", type=str, help="examples filename")
    return args.parse_args("")


def run(contractname, contractastname):

    args = get_args()
    
    agent = SingleStepAgent(args)

    target_contract = Contract(contractname, contractastname)

    starttime = datetime.datetime.now()
    
    output = agent.run(target_contract)
    
    endtime = datetime.datetime.now()
    
    output.append(target_contract.ques1_tokens)
    output.append(target_contract.an1_tokens)
    output.append(target_contract.ques2_tokens)
    output.append(target_contract.an2_tokens)

    total_tokens = target_contract.ques1_tokens+target_contract.an1_tokens+target_contract.ques2_tokens+target_contract.an2_tokens

    output.append(total_tokens)

    if(agent.model_name=="gpt35-turbo"):
        cost = (float(target_contract.ques1_tokens)+float(target_contract.ques2_tokens))*0.0000005+(float(target_contract.an1_tokens)+float(target_contract.an2_tokens))*0.0000015
    elif(agent.model_name=="gpt-4-turbo"):
        cost = (float(target_contract.ques1_tokens)+float(target_contract.ques2_tokens))*0.00001+(float(target_contract.an1_tokens)+float(target_contract.an2_tokens))*0.00003
    elif(agent.model_name=="deepseek-chat"):
        cost = (float(target_contract.ques1_tokens)+float(target_contract.ques2_tokens))*0.000002+(float(target_contract.an1_tokens)+float(target_contract.an2_tokens))*0.000008
    elif(agent.model_name=="deepseek-reasoner"):
        cost = (float(target_contract.ques1_tokens)+float(target_contract.ques2_tokens))*0.000004+(float(target_contract.an1_tokens)+float(target_contract.an2_tokens))*0.000016

    output.append(cost)
        
    output.append((endtime - starttime).seconds)
    
    return output

#run()