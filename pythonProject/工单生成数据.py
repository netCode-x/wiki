import  pandas as pd

data = pd.read_csv('work_orders.csv')
print(data.head(3).to_string())