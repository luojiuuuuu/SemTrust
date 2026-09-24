import os
import sys
import pandas as pd
import csv

from tabulate import tabulate
import wcwidth

from run_single_step_agent import run
from run_command_with_timeout import run_command_with_timeout
from result_proc import calculate_metrics, aver_time, csv_to_xlsx_with_pandas

import re 

def extract_version(contract_code):
    lines = contract_code.splitlines()
    for line in lines:
        if line.strip().startswith("pragma solidity"):
            # 使用正则表达式提取形如数字.数字.数字的字符串
            match = re.search(r'(\d+\.\d+\.\d+)', line)
            if match:
                return match.group(1)
    return ""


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

#testfolder="testfolder"

if __name__ == "__main__":
    testfolder = input("Please enter the name of the smart contract (set) to be tested: ")

    vul_list=['Unprotected SELFDESTRUCT Instruction', 'Exception Handling', 'Unexpected Ether balance', 'Reentrancy Attacks', 
            'Hash Collisions With Multiple Variable Length Arguments', 'Delegatecall to Untrusted Callee', 'Assert Violation', 'Gas Problem']

    csv_filename = testfolder+'/'+'vullists.csv'

    header = ['filename', 'Unprotected SELFDESTRUCT', 'Exception Handling', 'Unexpected Ether balance', 'Reentrancy Attacks', 
        'Hash Collisions', 'Dangerous Delegatecall', 'Assert Violation', 'Gas Problem',
        'ques1_tokens', 'an1_tokens', 'ques2_tokens', 'an2_tokens', 'total_tokens', 'cost', 'time']
    
    header1 = ['filename', 'Unprotected SELFDESTRUCT', 'Exception Handling', 'Unexpected Ether balance', 'Reentrancy Attacks', 
        'Hash Collisions', 'Dangerous Delegatecall', 'Assert Violation', 'Gas Problem']
    
    header2 = ['filename', 'ques1_tokens', 'an1_tokens', 'ques2_tokens', 'an2_tokens', 'total_tokens', 'cost', 'time']



    if(testfolder.endswith('.sol')):
        #print("wenjian")
        
        file = testfolder

        print("Test results for " + file +" :\n")

        with open(file,"r", errors='replace') as f:
            sourcecode = f.read() 
            #print(sourcecode)

        result = extract_version(sourcecode)
        #print(result)

        if(result==""):
            print("This file does not contain compiler version information.")

        #print(os.path.splitext(file)[0])

        ast_files=[]
        if(result!=""):
            run_command_with_timeout("solc-select install "+result)
            run_command_with_timeout("solc-select use "+result)
            run_command_with_timeout("solc \""+file+"\" --ast-compact-json -o \""+os.path.splitext(file)[0]+"\" --overwrite")
                
            if(os.path.isdir(os.path.splitext(file)[0])):
                ast_files = [file for file in os.listdir(os.path.splitext(file)[0]) if file.endswith('.ast')]
            else:
                print("The solidity source code has syntax errors and fails to compile.")
        if(len(ast_files)==0):
            print("The solidity source code has syntax errors and fails to compile.")

        result = run(file, os.path.splitext(file)[0]+'/'+ast_files[0])

        vullevel_flag=[0,0,0,0,0,0,0,0]

        vullevel_list=[]
        vullevel_list.append(file[:-4])
        for i in range(len(vul_list)):
            for j in range(len(result)):
                if(vul_list[i] in str(result[j])[3:]):
                    if(vullevel_flag[i]==0):
                        #vullevel_list.append(str(result[j])[1])
                        for k in range(len(str(result[j]))):
                            if(str(result[j])[k]>='A' and str(result[j])[k]<='Z'):
                                #print(str(result[j]))
                                #print(str(result[j])[k])
                                vullevel_list.append(str(result[j])[k])
                                break
                        vullevel_flag[i]=1
                    else:
                        #print(vullevel_list[i+1])
                        #print(str(result[j])[1])
                        if((vullevel_list[i+1]=="B" and str(result[j])[1]=="S") or (vullevel_list[i+1]=="S" and str(result[j])[1]=="M") or (vullevel_list[i+1]=="S" and str(result[j])[1]=="Q") or (vullevel_list[i+1]=="M" and str(result[j])[1]=="Q")):
                            #vullevel_list[i+1]=str(result[j])[1]
                            vullevel_list[i+1]=str(result[j])[2]
            if(vullevel_flag[i]==0):
                vullevel_list.append(' ')
        #print(vullevel_list)

        # for i in range(7):
        #     vullevel_list.append(str(result[len(result)-7+i]))

        info_list=[]
        info_list.append(vullevel_list[0])
        for i in range(7):
            vullevel_list.append(str(result[len(result)-7+i]))
            info_list.append(str(result[len(result)-7+i]))


    else:
        #print("wenjianjia")
        benchmark = input("Please enter the benchmark file name: ")

        testm = input("Please enter the test item (TPR/FPR/ACC/F1/Time): ")

        testfile=getFileName(testfolder,".sol")

        index = 0
        testfile_pro=[]
        for file in testfile:
            if(file[0:2]=="no"):
                testfile_pro.append(file)
                Pos1 = file.find("_")
                Pos2 = file.find(".")
                if(int(file[Pos1+1:Pos2])<=600):
                    index=index+1
            else:
                Pos1 = file.find("_")
                Pos2 = file.find(".")
                if(True):
                    testfile_pro.append(file)
        print("\n")
        print("Smart Contracts to be tested:")                                                                                                                                                            
        print(testfile_pro)
        print("\n")

        file_exists = os.path.isfile(csv_filename)

        with open(csv_filename, 'a', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # 如果文件不存在，写入表头
            if not file_exists:
                writer.writerow(header)

            data1=[]
            data1.append(header1)
            
            for file in testfile_pro:

                print("Test results for " + file +" :\n")

                with open(testfolder+'/'+file,"r", errors='replace') as f:
                    sourcecode = f.read() 
                    #print(sourcecode)

                result = extract_version(sourcecode)
                #print(result)

                if(result==""):
                    print("This file does not contain compiler version information.")
                    continue

                #print(os.path.splitext(file)[0])

                ast_files=[]
                if(result!=""):
                    # os.system("solc-select install "+result)
                    # os.system("solc-select use "+result)
                    # #print("solc \""+testfolder+'/'+file+"\" --ast-compact-json -o \""+testfolder+'/'+os.path.splitext(file)[0])
                    # os.system("solc \""+testfolder+'/'+file+"\" --ast-compact-json -o \""+testfolder+'/'+os.path.splitext(file)[0]+"\" --overwrite")
                    
                    run_command_with_timeout("solc-select install "+result)
                    run_command_with_timeout("solc-select use "+result)
                    run_command_with_timeout("solc \""+testfolder+'/'+file+"\" --ast-compact-json -o \""+testfolder+'/'+os.path.splitext(file)[0]+"\" --overwrite")
                        
                    if(os.path.isdir(testfolder+'/'+os.path.splitext(file)[0])):
                        ast_files = [file for file in os.listdir(testfolder+'/'+os.path.splitext(file)[0]) if file.endswith('.ast')]
                    else:
                        print("The solidity source code has syntax errors and fails to compile.")
                        continue
                if(len(ast_files)==0):
                    print("The solidity source code has syntax errors and fails to compile.")
                    continue

                result = run(testfolder+'/'+file, testfolder+'/'+os.path.splitext(file)[0]+'/'+ast_files[0])


                vullevel_flag=[0,0,0,0,0,0,0,0]

                vullevel_list=[]
                vullevel_list.append(file[:-4])
                for i in range(len(vul_list)):
                    for j in range(len(result)):
                        if(vul_list[i] in str(result[j])[3:]):
                            if(vullevel_flag[i]==0):
                                #vullevel_list.append(str(result[j])[1])
                                for k in range(len(str(result[j]))):
                                    if(str(result[j])[k]>='A' and str(result[j])[k]<='Z'):
                                        #print(str(result[j]))
                                        #print(str(result[j])[k])
                                        vullevel_list.append(str(result[j])[k])
                                        break
                                vullevel_flag[i]=1
                            else:
                                #print(vullevel_list[i+1])
                                #print(str(result[j])[1])
                                if((vullevel_list[i+1]=="B" and str(result[j])[1]=="S") or (vullevel_list[i+1]=="S" and str(result[j])[1]=="M") or (vullevel_list[i+1]=="S" and str(result[j])[1]=="Q") or (vullevel_list[i+1]=="M" and str(result[j])[1]=="Q")):
                                    #vullevel_list[i+1]=str(result[j])[1]
                                    vullevel_list[i+1]=str(result[j])[2]
                    if(vullevel_flag[i]==0):
                        vullevel_list.append(' ')
                #print(vullevel_list)

                # for i in range(7):
                #     vullevel_list.append(str(result[len(result)-7+i]))

                info_list=[]
                info_list.append(vullevel_list[0])
                for i in range(7):
                    vullevel_list.append(str(result[len(result)-7+i]))
                    info_list.append(str(result[len(result)-7+i]))

                #print(header)
                #print(vullevel_list)

                data1.append(vullevel_list[0:9])

                # 将行数据写入CSV文件
                writer.writerow(vullevel_list)

        print(tabulate(data1, headers="firstrow", tablefmt='grid'))

        print("\n")

        xlsx_filename = csv_filename.replace('csv','xlsx')

        csv_to_xlsx_with_pandas(csv_filename, xlsx_filename)

        # print("\n\n")
        # aver_time(xlsx_filename)
        
        print("\n\n")

        if(testm=="Time"):
            aver_time(xlsx_filename)
        else:
            #calculate_metrics("test_dataset/dataset_label.xlsx", xlsx_filename, testm)
            calculate_metrics(benchmark, xlsx_filename, testm)

        print("\n\n")
