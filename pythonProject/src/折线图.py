import matplotlib.pyplot as plt
from matplotlib import rcParams

rcParams['font.family']='SimHei'

month = ["1", "2", "3", "4", "5"]
sales = [12, 120, 90, 150, 130]
plt.plot(month, sales,color='orange',linewidth=1,marker='o',linestyle='--',label='产品A')

plt.title("2026年销售",color="red",fontsize=10)
plt.xlabel('月份')
plt.ylabel('销售量')
plt.legend(loc='upper left')



plt.show()               # 显示图形（不带参数）