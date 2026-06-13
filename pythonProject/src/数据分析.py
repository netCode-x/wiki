import pandas as pd
import numpy as np

raw_data = pd.DataFrame({
    'student_id': [1, 1, 2, 2],
    'semester': [1, 2, 1, 2],
    'math_Q1': [85, 88, 92, 90],
    'math_Q2': [87, 89, 90, 91],
    'eng_Q1': [78, 82, 85, 88],
    'eng_Q2': [80, 83, 86, 89]
})

print("原始数据: \n",raw_data)

match_log =  pd.melt(
     raw_data,
    id_vars=['student_id','semester'],
    value_vars=['math_Q1','math_Q2','eng_Q1','eng_Q2'],
    var_name='subject_quarter',
    value_name='score'
)
print('*'*30)
print(match_log)


