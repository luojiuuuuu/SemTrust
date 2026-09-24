import pandas as pd
import numpy as np

def calculate_metrics(file_a, file_b, testm):
    df_a = pd.read_excel(file_a, usecols=range(9))  # 只读取前9列
    df_b = pd.read_excel(file_b, usecols=range(9))

    if df_a.shape != df_b.shape:
        raise ValueError("两个表格的大小不一致")

    df_a = df_a.iloc[:, 1:]
    df_b = df_b.iloc[:, 1:]
    
    metric_table = {
        "TP": [],
        "FP": [],
        "TN": [],
        "FN": [],
        "TPR/Recall": [],
        "FPR": [],
        "ACC": [],
        "Precision": [],
        "F1": []
    }

    col_names = df_a.columns.tolist()

    #print(df_a.columns.tolist())
    #print(df_b.columns.tolist())  

    for col in col_names:
        actual = df_a[col].fillna('').astype(str).str.strip()
        predicted = df_b[col].fillna('').astype(str).str.strip()

        TP = FP = FN1 = FN2 = FN = TN = 0

        for a, p in zip(actual, predicted):
            if a in ['B', 'S', 'M', 'Q']:
                if p in ['B', 'S', 'M', 'Q']:
                    if (a == 'B') or (a == 'S' and p in ['S', 'M', 'Q']) or (a == 'M' and p in ['M', 'Q']) or (a == 'Q' and p == 'Q'):
                        TP += 1
                    else:
                        FN2 += 1
                else:
                    FN1 += 1
            else:
                if p in ['B', 'S', 'M', 'Q']:
                    FP += 1
                else:
                    TN += 1
        FN = FN1 + FN2
        ALL = TP + FP + TN + FN

        # 指标计算
        TPR = TP / (TP + FN) if TP + FN != 0 else 0
        FPR = FP / (FP + TN) if FP + TN != 0 else 0
        ACC = (TP + TN) / ALL if ALL != 0 else 0
        Precision = TP / (TP + FP) if TP + FP != 0 else 0
        F1 = 2 * Precision * TPR / (Precision + TPR) if (Precision + TPR) != 0 else 0

        metric_table["TP"].append(TP)
        metric_table["FP"].append(FP)
        metric_table["TN"].append(TN)
        metric_table["FN"].append(FN)
        metric_table["TPR/Recall"].append(round(TPR, 8))
        metric_table["FPR"].append(round(FPR, 8))
        metric_table["ACC"].append(round(ACC, 8))
        metric_table["Precision"].append(round(Precision, 8))
        metric_table["F1"].append(round(F1, 8))

    TP_sum = sum(metric_table["TP"])
    FP_sum = sum(metric_table["FP"])
    TN_sum = sum(metric_table["TN"])
    FN_sum = sum(metric_table["FN"])
    ALL_sum = TP_sum + FP_sum + TN_sum + FN_sum

    TPR_avg = TP_sum / (TP_sum + FN_sum) if (TP_sum + FN_sum) != 0 else 0
    FPR_avg = FP_sum / (FP_sum + TN_sum) if (FP_sum + TN_sum) != 0 else 0
    ACC_avg = (TP_sum + TN_sum) / ALL_sum if ALL_sum != 0 else 0
    Precision_avg = TP_sum / (TP_sum + FP_sum) if (TP_sum + FP_sum) != 0 else 0
    F1_avg = 2 * Precision_avg * TPR_avg / (Precision_avg + TPR_avg) if (Precision_avg + TPR_avg) != 0 else 0

    # 添加到末尾
    for key, value in zip(
        ["TP", "FP", "TN", "FN", "TPR/Recall", "FPR", "ACC", "Precision", "F1"],
        [TP_sum, FP_sum, TN_sum, FN_sum, TPR_avg, FPR_avg, ACC_avg, Precision_avg, F1_avg]
    ):
        metric_table[key].append(round(value, 8))

    col_names.append("Average")
    df_metrics = pd.DataFrame(metric_table, index=col_names).T

    # print("\n\n")
    # print(f"平均 TPR 为: {TPR_avg*100:.2f}%")
    # print("\n\n")
    # print(f"平均 FPR 为: {FPR_avg*100:.2f}%")
    # print("\n\n")
    # print(f"平均 ACC 为: {ACC_avg*100:.2f}%")
    # print("\n\n")
    # print(f"平均 F1-Score 为: {F1_avg*100:.2f}%")
    # print("\n\n")

    if(testm == "TPR"):
        print(f"平均 TPR 为: {TPR_avg*100:.2f}%")
    elif(testm == "FPR"):
        print(f"平均 FPR 为: {FPR_avg*100:.2f}%")
    elif(testm == "ACC"):
        print(f"平均 ACC 为: {ACC_avg*100:.2f}%")
    elif(testm == "F1"):
        print(f"平均 F1-Score 为: {F1_avg*100:.2f}%")
    else:
        print(f"Error!")

    #return df_metrics

def aver_time(file_path):

    # 读取 Excel 文件中的 "time" 列
    df = pd.read_excel(file_path)

    # 检查是否有 "time" 列
    if "time" not in df.columns:
        raise ValueError("Excel 文件中没有名为 'time' 的列")

    # 去除空值并转换为浮点型
    time_values = pd.to_numeric(df["time"], errors='coerce').dropna()

    # 计算平均值
    average_time = time_values.mean()

    # 输出结果
    print(f"平均运行时间为: {average_time:.4f}")

# # 使用路径
# file_a = "test_dataset/dataset_label.xlsx"
# file_b = "test_dataset_results/vullists_dschat_cost.xlsx"

# # 计算
# results_df = calculate_metrics(file_a, file_b)

# # 保存为Excel
# results_df.to_excel("vulnerability_detection_metrics.xlsx")

# aver_time(file_b)

import pandas as pd

def csv_to_xlsx_with_pandas(csv_filename, xlsx_filename):
    df = pd.read_csv(csv_filename, dtype=str, keep_default_na=False)
    df.to_excel(xlsx_filename, index=False, engine='openpyxl')

# 调用函数进行转换
#csv_to_xlsx_with_pandas('test_dataset/vullists.csv', 'test_dataset/vullists.xlsx')

# aver_time('test_dataset/vullists.xlsx')
# calculate_metrics("test_dataset/dataset_label.xlsx", 'test_dataset/vullists.xlsx', "TPR")

