import collections
import transformers
from huggingface_hub import login
access_token = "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"
login(token = access_token)
#tokenizer = transformers.AutoTokenizer.from_pretrained('meta-llama/Llama-2-70b-chat-hf', access_token = access_token)
tokenizer = transformers.AutoTokenizer.from_pretrained('meta-llama/Meta-Llama-3-70B', access_token = access_token)
#print(len('I spoke in Bengali'))
#print(len(tokenizer.encode('I spoke in Bengali')))

import os
import sys
import pandas as pd

from run_single_step_agent import run

import argparse
from contract import Contract

from dotenv import load_dotenv

from agents.single_step_agent import SingleStepAgent

import tiktoken

def getFileName(path,suffix):
    # 获取指定目录下的所有指定后缀的文件名 
    input_template_All=[]
    f_list = os.listdir(path)#返回文件名
    for i in f_list:
        # os.path.splitext():分离文件名与扩展名
        if os.path.splitext(i)[1] == suffix:
            input_template_All.append(i)
            #print(i)
    return input_template_All

testfolder="漏洞库1.1/test"
#testfolder="漏洞库1.1/Insufficient Gas Griefing & DoS With Block Gas Limit"
#testfolder="漏洞库1.1/Exception Handling"
#testfolder="漏洞库1.1/SWC-110 Assert Violation"
#testfolder="漏洞库1.1/SWC-112 Delegatecall to Untrusted Callee"
#有问题
#testfolder="漏洞库1.1/SWC-133 Hash Collisions With Multiple Variable Length Arguments"
#有问题
#testfolder="漏洞库1.1/Unexpected Ether balance"
#testfolder="漏洞库1.1/Unprotected SELFDESTRUCT Instruction"
#testfolder="漏洞库1.1/Re-entrancy Attacks/[M] Protect External Calls"
#testfolder="漏洞库1.1/Re-entrancy Attacks/[S] Use Check-Effects-Interaction"

testfile=getFileName(testfolder,".sol")

#print(a)
index = 0
testfile_pro=[]
for file in testfile:
    if(file[0:2]=="no"):
        #print(file)
        testfile_pro.append(file)
        Pos1 = file.find("_")
        Pos2 = file.find(".")
        if(int(file[Pos1+1:Pos2])<=30):
            index=index+1
    else:
        Pos1 = file.find("_")
        Pos2 = file.find(".")
        #print(file[Pos1+1:Pos2])
        if(int(file[Pos1+1:Pos2])<=30+index):
            #print(file)
            testfile_pro.append(file)
#testfile_pro.sort(reverse=True)                                                                                                                                                              
print(testfile_pro)

output_csv=[]

for file in testfile_pro:
    target_contract = Contract(testfolder+'/'+file)
    codelen = []

    codelen.append(file[:-4])

    codelen.append(len(tokenizer.encode(target_contract.code_str)))

    output_csv.append(codelen)
 

column = ['filename', 'codelen']

vullists=pd.DataFrame(columns=column,data=output_csv)
 
vullists.to_csv(testfolder+'/'+'codelen.csv')
    