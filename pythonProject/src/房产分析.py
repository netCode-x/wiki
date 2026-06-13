
import  pandas as pd
from matplotlib import  rcParams
rcParams['font.sans-serif']=['SimHei']
df =pd.read_csv('data/house_sales.csv')
print('总的记录数: ', len(df))
print('字段colunm的数量: ', len(df.columns))

df.drop(columns='origin_url',inplace=True)

df.dropna(inplace=True)
print(df.isna().sum())

print(len(df))
print(df.duplicated().sum())
df.drop_duplicates(inplace=True)
print(df.duplicated().sum())
df['area']= df['area'].str.replace('㎡','').astype(float)
print(df.head(5).to_string())








