import  pandas as pd

data =pd.read_excel('data/movie_test01.xlsx')

# 处理缺失值
def  isna():
    if  data.isna().any().any():
        return data.dropna(subset=True)
    else:
        return  data
data = isna()
data['year']=data['type'].str.extract(r'(\d{4})')[0].astype('int')
data['nation'] = data['type'].apply(lambda x:x.split('/')[1].strip())
data['category'] = data['type'].apply(lambda x:x.split('/')[2].strip())

writer=pd.ExcelWriter('data/temp.xlsx')

type_list=[]
for i in data['category'].unique():
    for ty in i.split(' '):
        type_list.append(ty)
type_list =set(type_list)
for  ty in type_list:
    data[data['category'].str.contains(ty)].to_excel(writer,sheet_name=str(ty))
writer.close()
print('导出成功')





