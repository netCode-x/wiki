# Linux 基础知识

### 核心概念：Linux/Unix 文件描述符



在 Linux/Unix 系统中，每个进程（包括你的 Shell 和 Docker 命令）启动时，操作系统都会自动为其打开三个 **默认管道**：

| 文件描述符 | 名称     | 符号     | 默认指向 | 用途                           | 存在周期 |
| :--------- | :------- | :------- | :------- | :----------------------------- | -------- |
| **0**      | 标准输入 | `stdin`  | 键盘     | 程序读取输入（如 `read` 命令） | 永远存在 |
| **1**      | 标准输出 | `stdout` | 终端屏幕 | 程序输出**正常**信息           | 永远存在 |
| **2**      | 标准错误 | `stderr` | 终端屏幕 | 程序输出**错误**信息           | 永远存在 |

而如何应用这些默认的管道， 这里就需要引入一个 **引用文件描述符  —->  &**  , 它在不同的位置担任不同的角色

| 位置              | 作用           | 含义                                                         |
| ----------------- | -------------- | ------------------------------------------------------------ |
| & 在重定向中      | 引用文件描述符 | **`&` 告诉 Shell："后面跟的是文件描述符编号，不是文件名"**   |
| & 在命令末尾      | 后台运行       | **让命令在后台运行**，Shell 不会等待它执行完，立即返回提示符让你继续输入其他命令 |
| && 作为逻辑运算符 | 并且的意思     | **只有当 `command1` 执行成功（退出码为 0）时，才执行 `command2`** |



### 退出码含义

Shell 中，每个命令或脚本执行完成后都会返回一个**整数**给调用者：

| 退出码  | 含义                                    |
| :------ | :-------------------------------------- |
| `0`     | **成功**（Success）                     |
| `1-255` | **失败**（Failure），具体数字可以自定义 |

**核心规则**：`0` 代表成功，非 `0` 代表失败。**`$?`** 是 Shell 中的一个特殊变量，它保存着**最近一次执行的命令的退出码**







# Python 学习笔记

>- 配置基本环境： 下载     [python-3.11.0-amd64](https://www.python.org/ftp/python/3.11.0/python-3.11.0-amd64.exe)    
>- 给pip 配置清华源： pip config set global.index-url https://mirrors.tuna.tsinghua.edu.cn/pypi/web/simple  ，执行后，如果有反馈类似 `Writing to ...` 的路径信息，就说明配置已保存

1. .\venv\Scripts\Activate.ps1  激活环境
2. pip install -r requirements.txt 安装依赖
3. 启动项目： python -m uvicorn app.main:app --reload





## 一、基础语法

### 1. 字面量

代码中被写下来的固定的值。Python中常用的值（数据）类型有：整数、浮点数、字符串等。

### 2. 注释

- **单行注释**：以 `#` 开头，`#` 和注释内容一般建议以一个空格隔开。
- **多行注释**：以一对三个双引号 `"""` 引起来解释说明一段代码。

### 3. 变量

- **定义格式**：`变量名 = 变量值`。
- 变量名：每个变量自己的名称。
- `=`：表示赋值。
- 变量值：每个变量储存的值。

### 4. 数据类型查看与转换

- 使用 `type(变量)` 查看数据的类型。
- 常用转换：`str()`、`int()`、`float()` 等，任何类型都可以通过 `str()` 转换成字符串。

### 5. 标识符

- **命名规则**：只允许出现英文、中文、数字（不能开头）、下划线 `_`。
- 大小写敏感，不可使用关键字。

### 6. 运算符

- **算术运算符**：`+`、`-`、`*`、`/`、`//`、`%`、`**`。
- **赋值运算符**：`=`、`+=`、`-=` 等。
- **比较运算符**：`==`、`!=`、`>`、`<`、`>=`、`<=`。

### 7. 字符串扩展知识

- 三种定义方式：单引号、双引号、三引号。
- 字符串拼接：使用 `+` 号。
- 字符串格式化：`%s`、`format()`、`f"{变量}"`。
- 字符串精度控制：`m.n` 格式控制。

### 8. 数据输入

使用 `input()` 语句从键盘获取输入。

------

## 二、判断语句

### 1. 布尔类型

- `True` 表示真，`False` 表示假。
- `True` 本质上记作1，`False` 记作0。
- 通过比较运算符得到布尔类型结果。

### 2. 逻辑运算符

- `and`：逻辑与，两边都为真才为真。
- `or`：逻辑或，一边为真即为真。
- `not`：逻辑非，取反。
- 优先级：`not > and > or`。

### 3. if 判断语句

- **基本格式**：`if 条件:` 条件成立时执行。
- **if-else 格式**：条件成立执行if，否则执行else。
- **if-elif-else 格式**：多条件判断。
- **嵌套判断**：满足前置条件后进行二次判断。

------

## 三、循环语句

### 1. while 循环

条件满足时无限执行。

python

```
while 条件:
    条件为True时重复执行
```



### 2. for 循环

对一批内容进行逐个处理。

python

```
for 临时变量 in 待处理数据集:
    循环满足条件时执行的代码
```



待处理数据集也称之为可迭代对象。

### 3. range 函数

- `range(num)`：获取从0开始到num结束的数字序列（不含num）。
- `range(num1, num2)`：获取从num1到num2的数字序列（不含num2）。
- `range(num1, num2, step)`：指定步长。

### 4. 循环中断

- **continue**：暂时跳过本次循环，直接进入下一次。
- **break**：直接结束所在循环。

------

## 四、函数使用

### 1. 函数基础

- **定义**：组织好的、可重复使用的、用来实现特定功能的代码段。
- **完整格式**：

python

```
def 函数名(传入参数):
    函数体
    return 返回值
```



- 传入参数：形参与实参，参数间用逗号分隔。

### 2. 返回值与 None 类型

- 使用 `return` 返回结果，函数体在遇到return后结束。
- 如果没有return，函数返回值为 `None`。
- 在if判断中，None等同于False。

### 3. 函数的嵌套调用

一个函数里面调用另外一个函数。

### 4. 变量作用域

- **局部变量**：定义在函数体内部的变量，只在函数内部生效。
- **全局变量**：在函数体内外都能生效的变量。
- 使用 `global` 关键字可在函数内部修改全局变量。

### 5. 函数进阶

- **多返回值**：`return a, b`。
- **传参方式**：位置参数、关键字参数、缺省参数、不定长参数。
- **函数作为参数传递**。
- **lambda 匿名函数**：`lambda 传入参数: 函数体(一行代码)`。

------

## 五、数据容器

### 1. 列表 (list)

- **定义**：`变量名称 = [元素1, 元素2, ...]`。
- **下标索引**：正向从0开始，反向从-1开始。
- **嵌套列表索引**：`列表[外层下标][内层下标]`。
- **常用操作**：`append()`、`extend()`、`insert()`、`del`、`pop()`、`remove()`、`clear()`、`count()`、`index()`、`len()`。

### 2. 元组 (tuple)

- **定义**：`变量名称 = (元素1, 元素2, ...)`。
- **特点**：不可修改，单元素元组需加逗号。
- **常用操作**：`index()`、`count()`、`len()`。

### 3. 字符串 (str)

- 不可修改的数据容器，支持下标索引。
- **常用操作**：`index()`、`replace()`、`split()`、`strip()`、`count()`、`len()`。

### 4. 序列的切片

- **语法**：`序列[起始位置:结束位置:步长]`。
- 从序列中取出一个子序列。

### 5. 集合 (set)

- **定义**：`变量名称 = {元素1, 元素2, ...}`。
- **特点**：不支持重复元素（自带去重）、内容无序、不支持下标索引。
- **常用操作**：`add()`、`remove()`、`pop()`、`clear()`、`difference()`、`difference_update()`、`union()`、`len()`。

### 6. 字典 (dict)

- **定义**：`变量名称 = {key:value, ...}`。
- **特点**：Key不可重复，不支持下标索引，通过Key获取Value。
- **常用操作**：获取值、新增/更新元素、`pop()`、`clear()`、`keys()`、`len()`。

### 7. 数据容器对比

| 容器   | 是否支持下标      | 是否可修改 | 是否有序 | 是否可重复  |
| :----- | :---------------- | :--------- | :------- | :---------- |
| 列表   | 支持              | 可修改     | 有序     | 可重复      |
| 元组   | 支持              | 不可修改   | 有序     | 可重复      |
| 字符串 | 支持              | 不可修改   | 有序     | 可重复      |
| 集合   | 不支持            | 可修改     | 无序     | 不可重复    |
| 字典   | 不支持（通过Key） | 可修改     | 无序     | Key不可重复 |

------

## 六、文件基础操作

### 1. 文件编码

- 编码是内容和二进制间转换的规则。
- 推荐使用 UTF-8 编码。

### 2. 文件操作

#### (1) 打开文件

python

```
open(name, mode, encoding)
```



- name：目标文件名（可包含路径）。
- mode：访问模式（r/w/a）。
- encoding：编码格式（推荐UTF-8）。

#### (2) 访问模式

| 模式 | 描述                                 |
| :--- | :----------------------------------- |
| r    | 只读，指针在开头（默认）             |
| w    | 写入，覆盖原有内容，文件不存在则创建 |
| a    | 追加，文件不存在则创建               |

#### (3) 读取方法

- `read(num)`：读取指定长度字节。
- `readline()`：读取一行。
- `readlines()`：读取全部行，返回列表。
- `for line in 文件`：for循环逐行读取。

#### (4) 写入与追加

- 使用 `write()` 写入，调用 `flush()` 或 `close()` 才能真正写入文件。
- w模式清空原内容，a模式在末尾追加。

#### (5) 自动关闭

使用 `with open() as f` 可以自动关闭文件。

------

## 七、异常处理

### 1. 异常概念

程序运行过程中出现的错误，也称为BUG。

### 2. 捕获异常

#### (1) 基本语法

python

```
try:
    可能发生错误的代码
except:
    如果出现异常执行的代码
```



#### (2) 捕获特定异常

python

```
try:
    可能发生错误的代码
except 异常名 as 别名:
    如果出现异常执行的代码
```



- `Exception` 可以捕获所有类型异常。

#### (3) 捕获多个异常

python

```
except (异常名1, 异常名2) as 别名:
```



#### (4) else 和 finally

- `else`：无异常时执行。
- `finally`：无论是否异常都执行。

### 3. 异常的传递性

异常会从内层向外层传递，可在主函数中统一捕获处理。

------

## 八、模块与包

### 1. 模块

一个Python文件（.py）就是一个模块，能定义函数、类和变量。

### 2. 模块导入

python

```
[from 模块名] import [模块|类|变量|函数|*] [as 别名]
```



常用组合形式：

- `import 模块名`
- `from 模块名 import 功能`
- `from 模块名 import *`
- `import 模块名 as 别名`
- `from 模块名 import 功能名 as 别名`

### 3. 自定义模块

自己编写的.py文件可作为模块导入使用。

注意事项：

- 使用 `if __name__ == '__main__':` 区分测试代码。
- 同名功能后导入的会覆盖前面的。
- `__all__` 变量可限制 `from xxx import *` 的导入范围。

### 4. 包

- 包是一个包含 `__init__.py` 文件的文件夹。
- 本质依然是模块，用于分类管理。
- 导入方式：`import 包名.模块名`。

### 5. 第三方包安装

- 科学计算中常用的： numpy 包
- 数据分析中常用的： pandas 包
- 大数据计算中常用哦那个的 pyspark、apache-flink 包
- 图形可视化常用的： matplotlib、pyecharts
- 人工智能常用的： tensorflow

- 使用 pip 安装：`pip install 包名称`。
- 加速安装：`pip install -i https://pypi.tuna.tsinghua.edu.cn/simple 包名称`。

------

## 九、面向对象

### 1. 面向对象概念

- 万物皆对象，用类描述事物的属性和行为。
- 类：设计图纸；对象：基于图纸生产的实体。

### 2. 类与对象

#### (1) 基本语法

python

```
class 类名称:
    类的属性(成员变量)
    类的行为(成员方法)

对象名 = 类名称()
```



#### (2) 成员变量与成员方法

- 成员变量：定义在类内部的变量。
- 成员方法：定义在类内部的函数，必须包含 `self` 参数。
- 在方法内部访问成员变量必须使用 `self`。

#### (3) 构造方法 `__init__()`

快速为对象属性赋值。

#### (4) 魔术方法

- `__str__`：字符串表示。
- `__lt__`：小于比较。
- `__le__`：小于等于比较。
- `__eq__`：相等比较。

### 3. 面向对象三大特性

#### (1) 封装

- 将属性和方法封装在类内部。
- 私有成员：以 `__` 开头，外部无法直接访问。

#### (2) 继承

- **单继承**：`class 类名(父类名):`。
- **多继承**：`class 类名(父类1, 父类2, ...):`。
- 多个父类有同名成员时，以继承顺序（左优先）为准。
- **复写**：子类重新定义父类同名方法。

#### (3) 多态

- 以父类做定义声明，以子类做实际工作，获得同一行为不同状态。
- **抽象类**：包含抽象方法（只含pass）的类，要求子类必须实现。

------

## 十、类型注解

### 1. 为什么需要类型注解

- 帮助IDE进行代码提示和类型推断。
- 帮助开发者对变量进行类型备注。

### 2. 变量的类型注解

#### (1) 语法格式

python

```
变量名: 类型 = 值
```



#### (2) 基础类型

python

```
age: int = 18
name: str = "观止"
is_student: bool = True
```



#### (3) 数据容器

python

```
my_list: list[int] = [1, 2, 3]
my_tuple: tuple[int, str, bool] = (1, "a", True)
my_set: set[int] = {1, 2, 3}
my_dict: dict[str, int] = {"key": 100}
```



### 3. 函数的类型注解

标注形参和返回值数据类型。

python

```
def 函数名(参数: 类型) -> 返回值类型:
    pass
```



### 4. Union 联合类型

当数据类型不唯一时使用。

python

```
from typing import Union
变量: Union[int, str] = "hello"
```



------

## 十一、操作MySQL

### 1. 安装 pymysql

bash

```
pip install pymysql
```



通过第三方库 pymysql 完成对MySQL数据库的操作。

### 2. 基本使用

#### (1) 建立连接

python

```
from pymysql import Connection

conn = Connection(
    host='localhost',
    port=3306,
    user='root',
    password='root'
)
```



#### (2) 执行SQL

- 创建游标对象。
- 使用 `游标对象.execute()` 执行SQL语句。
- 查询后使用 `游标对象.fetchall()` 获取结果（封装入嵌套元组）。

#### (3) 提交更改

- pymysql执行数据更改的SQL时默认需要手动commit确认。
- 可在构建连接时设置 `autocommit=True` 自动提交。

#### (4) 关闭连接

python

```
conn.close()
```



------

## 十二、高阶技巧

### 1. 闭包

- **定义**：在函数嵌套前提下，内部函数使用外部函数变量，且外部函数返回内部函数。
- **修改外部变量**：使用 `nonlocal` 关键字声明。
- **优点**：变量更安全。
- **缺点**：额外内存占用。

### 2. 装饰器

#### (1) 基本概念

- 在函数A的基础上增加新功能，但不修改原有函数。
- 外部函数接收函数作为参数，内部函数添加新功能后调用原函数。

#### (2) 语法糖

使用 `@装饰器名` 简化调用。

python

```
@remind
def sleep():
    print("睡眠中...")
```



#### (3) 多个装饰器

谁离被装饰函数最近谁先执行。

### 3. 设计模式

- **单例模式**：确保一个类只有一个实例，并提供全局访问点。
- **工厂模式**：创建对象时不向客户端暴露创建逻辑。

------

**注：** 以上笔记内容均来源于原文链接，部分知识点通过搜索进行了补充整理。如需查看完整代码示例和详细讲解，请参考原文链接。



# python 数据可视化

## 选择 NumPy 的原因及其工作原理

> 多维数组是 NumPy 库的中心数据结构，通常代表值的网格。NumPy 的 ndarray 是一个同构的 n 维数组对象，描述了类似类型的元素或项的集合。在这些 [ndarrays](https://numpy.org/doc/stable/reference/arrays.html) 中，每个项都包含大小相同的内存块，且每个内存块都采用同一识别方式。这能够高效、快速、轻松地处理科学计算的数据

![img](./assets/img-1.png)

NumPy 数组运算速度比 Python Lists 要快，因为 NumPy 数组是类似数据类型的编译，并且在内存中密集打包。相比之下，Python Lists 可以具有不同的数据类型，在系统执行计算时会增加对这些数据类型的限制。

### 索引与切片

````arr
import numpy as np

#一维数组
arr = np.random.randint(1,100,20)
print(arr)

print(arr[:]) # start:end+1 左包右不包

print(arr[ (arr>10) & (arr<70) ]) # 布尔类型索引

#二维数组
arr2=np.random.randint(1,100,(4,8))
print(arr2)

print(f"二维数组精确取值："，arr2[3,4]) # 基本索引

print(f"精确索引:" , arr2[3,:2]) # 行 列 ，然后又在指定行 按照步长取值

print(f"嵌套二维数组 布尔", arr2[2][ arr2[2] < 30])


print(arr2[:,3])  # 获取列数据
````

### 基本数学函数

1. 计算平方根： sqrt
2. 计算指数： exp
3. 计算自然对数：log
4. 计算三角函数： sin  cos   tan 
5. 计算绝对值： abs 
6. 计算a  的 b 次幂： power
7. 四舍五入： round

统计函数

- 求和： sum
- 平均值： mean
- 中位数： median ,  奇数： 排序后中间的数值， 偶数： 中间的两个数的平均值
- 方差： var  , 用来计算数值的离散程度的
- 标准差： std , 测算标准的离散程度
- 累计和： cumsum  ,  
- 累计乘： cumprod

比较函数

- 大于： greater
- 小于： less
- 等于： equal
- where(条件，真，假)； 类似于 三目运算符

排序函数

np.random.seed(0); 设置种子，每次更新都不会变

1.  arr.sort() : 排序，会改变原数据，  np.sort(arr)  排序，不会改变源数据
2. 去重， unique
3. 两个数组的拼接： concatenate 

-  矩阵运算：  A @ B  点积  ，  A 行和 B 列乘积 后   



## pandas



### series 常用方法

| 方法            | 说明                                 | 方法          | 说明                                                     |
| --------------- | ------------------------------------ | ------------- | -------------------------------------------------------- |
| head()          | 查看前n 行数据，默认5行              | max()         | 最大值                                                   |
| tail()          | 查看后n 行数据，默认5行              | var()         | 方差                                                     |
| isin()          | 判断元素是否包含子啊参数集合中       | std()         | 标准差                                                   |
| isna            | 判断是否为缺失值（如 NAN 或者 None） | median()      | 中位数（排序后的）                                       |
| sum()           | 求和，自动忽略缺失值                 | mode()        | 众数（可返回多个）                                       |
| mean()          | 平均值                               | quantile(q)   | 分位数， q 取 0~1 之间                                   |
| min()           | 最小值                               | describe()    | 常见统计信息{count、mean、std 、min、25%、%50、%75、max} |
| value_counts()  | 每个唯一值的出现次数                 | sort_values() | 按值排序                                                 |
| count()         | 非缺失值数量                         | replace()     | 替换值                                                   |
| nunique()       | 唯一值个数（去重）                   | keys()        | 返回Series 的索引对象                                    |
| unique()        | 获取去重后的值数组                   |               |                                                          |
| drop_duplicates | 去除重复项                           |               |                                                          |
| sample()        | 随记抽样                             |               |                                                          |
| sort_index()    | 按索引排序                           |               |                                                          |

> 需要注意的是，IQR 的计算方式是
>
> - Q1= quantile(0.25)
>
> - Q3=quantile(0.72)
>
> - IQR = Q3-Q1
>
>   低位价格= Q1-1.5*IQR
>
>   高位价格=Q3+1.5*IQR
>
>   - 低于 Q1−1.5×IQR*Q*1−1.5×*I**QR* 或高于 Q3+1.5×IQR*Q*3+1.5×*I**QR* 的值被视为**温和异常值**
>   - 低于 Q1−3×IQR*Q*1−3×*I**QR* 或高于 Q3+3×IQR*Q*3+3×*I**QR* 被视为**极端异常值**

### dataframe  的属性

| 属性    | 说明                  | 属性   | 说明                                                         |
| ------- | --------------------- | ------ | ------------------------------------------------------------ |
| index   | DataFrame 的行索引    | loc[]  | 显式索引，按行列标签索引或**切片** , 切片时，显示从什么到哪里 loc[‘2023’:’2024’] ,表示2023到2024 |
| values  | DataFrame  的值       | iloc[] | 隐式索引，按行列位置索引或**切片**                           |
| dtypes  | DataFrame  的元素类型 | at[]   | 使用行列标签访问单个元素                                     |
| shape   | DataFrame 的形状      | iat[]  | 使用行列位置访问单个元素                                     |
| ndim    | DataFrame 的维度      | T      | 行列转置                                                     |
| size    | DataFrame 的 元素个数 |        |                                                              |
| columns | DataFrame 的列表签    |        |                                                              |

### dataframe 常见方法

| 方法              | 说明                 | 方法          | 说明                   |
| ----------------- | -------------------- | ------------- | ---------------------- |
| value_counts()    | 每个唯一值的出现次数 | sort_values() | 按值排序               |
| count()           | 非缺失值数量         | replace()     | 替换值                 |
| duplicated()      | 是否重复             | nlargest()    | 返回某列最大的n 条数据 |
| drop_duplicates() | 去除重复项           | nsmallest()   | 返回某列最小的n 条数据 |
| sample()          | 随机抽样             | rename()      | 重命名                 |
| replace()         | 替换值               |               |                        |
| sort_index()      | 按索引排序           |               |                        |



### 清洗数据

####      缺失值的处理

1.  缺失值的确认

   ```python
   # 在做数据处理时，有时候需要对缺失值进行确认
   1. 首先需要判断是否有缺失值  isna  or   isnull   （这两个都可以检查缺失值）
       # 假设是  Serice 结构，
       
       import  pandas as pd
       df = pd.Series([1,2,3,4,5,6,None])
       def isna():
           if df.isna().values.any():
                  print('有缺失值')
   
       # 假设 是  DataFrame 结构, 除上面的方式外可以根据某列进行判断
       
       df = pd.DataFrame([[1,pd.NA,2],[2,3,4],[None,4,6]])
       def isna():
           if df['type'].isna().any():
              print('有缺失值')        
   ```

2.  缺失值的删除和替换

   ````python
   
   # 该 删除 是删除缺失值所在的行，保留 没有缺失值的行
   df= pd.DataFrame([[1,pd.NA,2],[2,3,4],[None,4,6]])
   
   def  isanl():
       if df.isna().values.any():
           return df.dropna()
       else:
           return df
   df = isanl()    
   print(df)
   
   # 但是，有时候，我们不能删除因为某行中 某个位置上有缺失值就整行都删除，所以需要判断
   
   df.dropna(how='all')  # 如果所有的值都是缺失值，删除这一行
       1. 默认不写入， 删除存在缺失值的行
       2. how='all' 如果所有的值都是缺失值，删除这一行
       3. thresh = 3  如果至少有n个值不是缺失值，就保留
       4. axis = 1   剔除 存在缺失值的 列
       5. subset = ['列明'] ， 若某列有缺失值，删除这一行
   
   
       
   # 填充缺失值
     # 固定数值填充
       df= df.fillna({'列名': 20})  # 给他配置一个默认的值
     # 向前拿数据进行填充,ffill, 只向后填充，不向前
     # 如果你这一行某个数据是空的，就看上一行同一列有没有数据，如果有就抄过来；没有就继续往上找
       df= df.ffill()
   
     # 向后拿去数据进行填充
       df = df.bfill().tail()
   ````

   

#### 数据类型转化

```python

# 数据重复处理
data= {
    "name":['alice','alice','bob','alice','jack','bob'],
    "age":[26,25,30,25,35,30],
    "city":['NY','NY','LA','NY','SF','LA']
}
df =pd.DataFrame(data)

# 检测 是否有重复数据
df.duplicated() # 若一行数据都一样的，标记为 true
# 删除 重复数据
df.drop_duplicates(subset=['列名称'])
   1. subset=['列名称'] ， 若不指定，默认删除重复的那行数据，指定了列就是按照某列进行去重
   2. keep='last' , 保留最后依次或者最新一次出现行 


# 数据类型转化  astype() 进行转换
df['age'] = df['age'].astype('int16')
  1. category
  2. int
  3. boolen
更多时候，我们需要将str 转化为  boolen 类型进行计算， 这里的map 作用是映射
    df['is_male']=df['gender'].map({'Female': True,'Male':False})
```



#### 数据变形

```python
import  pandas as pd

data={
    'ID':[1,2],
    'name':['alice smith','bob smith'],
    'Math':[90,85],
    'English':[88,92],
    'Science':[95,89]
}
df= pd.DataFrame(data)

# 行列转置
 df.T
   
# 将宽表 转化成长表
    pdf=pd.melt(df,id_vars=['ID','name'],var_name='科目',value_name='分数')
    pdf.sort_values('name')
# 将长表 转化为 宽表
    pdf1=pd.pivot(pdf,index=['ID','name'],columns='科目',values='分数')
    
    
=====================================================================================

# 分列

data={
    'ID':[1,2],
    'name':['alice smith','bob smith'],
    'Math':[90,85],
    'English':[88,92],
    'Science':[95,89]
}
df= pd.DataFrame(data)
df[['first_name','last_name']] = df['name'].str.split(' ',expand=True)


```



####  数据分箱

```
pd.cut(x, bins, ...)
```

- `x`：要进行分箱的一维数组或 Series
- `bins`：**分箱规则**（必需），可以是：
  - **整数**：将数据等宽分成 n 段 区间
  - **序列**：自定义分箱边界，如 `[0, 60, 80, 100]`
  - **IntervalIndex**：自定义区间
- labels
  -    将其归类指定类别中

````python
import  pandas as pd
df =pd.read_csv('data/employees.csv')
df.head(5)

# 分箱操作 （等距划分）， qcut 是 等平划分
pd.cut(df1['salary'],bins=2)


df.set_index(inplace=True)   df.reset_index(inplace=True)  df.rename()
````



#### 分组集合

> # 分组聚合
>
> df.groupby(‘分组的字段’)[‘聚合的字段’]. 聚合函数()

```python
df.groupby('department_id').get_group(10) # 查看具体的某个分组数据
# 不需要改变索引，直接分组
weekly_group = df.groupby(pd.Grouper(key='工单创建时间', freq='W'))
```





#### 时间数据处理

```python
import pandas as pd
date=pd.Timestamp('2026-06-09 10:22:00')
# 基本属性
print(type(date)) #  <class 'pandas.Timestamp'>\
print("年",date.year)
print("月",date.month)
print("日",date.day)
print(date.hour,date.minute,date.second)
print("季度",date.quarter)
print("是否是月底",date.is_month_end)

# 基本方法
print('星期几',date.day_name())
print(' 转化为天',date.to_period('D')) # 2026-06-09 , 季度-Q，  年度-Y  月度-M 周-W

```

字符串转换为日期类型

如下， 当 获取到的类型是Series,要通过转换器 dt 进行转换

1.   str  转换为 datetime

   -   date = pd.to_datetime(‘2024-05-26 10:23:00’)

     ​    转换格式， date.dt.strftime(‘%Y-%m-%d’)

2. dataFrame  转为 datetime

   -   df[‘datetime’] = pd.to_datetime(df[‘date’])

        转换格式， df[‘datetime’]..dt.strftime('%Y-%m-%d')

        df['工单创建时间'] = pd.to_datetime(df['工单创建时间'])

3.  csv 日前转换

     df = pd.read_csv(“date/weather.csv”,parse_dates=[‘date’])

      df.info()

4. 日期数据作为索引

    df.set_index(“date”,inplace=True)  # inplace=True , 设置了元数据索引生效，原地生效

5. 时间间隔

     需要将日期作为索引才可以

   -  使用  resample（‘W’）.size()  ， 按照周重采样，数据会被汇总成以每周为单位的单一行，原有的每日多行数据会根据你指定的聚合函数进行合并 

       常用频率（`Rule`）参数

     - `'W'`：按每周的最后一天（默认周日）进行重采样。
     - `'W-MON'`：按每周一作为新的一周的开始。
     - `'W-SUN'`：按每周日作为开始。 [[1](https://cloud.tencent.com/developer/article/2321621)]

     需要注意的是：

     **索引必须是时间类型：** 进行 `resample` 之前，确保你的 DataFrame 的索引（Index）是 `datetime64` 类型，如果不是，需要先用 `pd.to_datetime()` 转换。

     **必须加聚合函数：** `resample('W')` 仅仅创建了一个分组对象，必须在其后紧跟如 `.sum()`、`.mean()` 或 `.max()` 等函数，重采样后的数据才会真正生成

   不需要改变索引，直接分组

   ```python
   # 使用 groupby + Grouper（最推荐，自动处理跨年周）
   result = df.groupby(pd.Grouper(key='工单创建时间', freq='W-MON')).agg(
       工单数量=('工单号', 'count'),
       平均评分=('评分', 'mean'),
       评分标准差=('评分', 'std'),
       状态分布=('工单状态', lambda x: x.value_counts().to_dict())
   ).reset_index()
   
   print(result)
   ```

   > **注意**：`freq='W-MON'` 表示以周一为一周的开始，`'W-SUN'` 表示周日。默认 `'W'` 是周日结束。根据业务需要选择。





## matplotlib

### 折线图配置

```python
result = df.groupby(pd.Grouper(key='工单创建时间',freq='W-MON')).agg(
    工单量=('工单号','count')
).reset_index()
result =result[result['工单量'] !=0]

# 折线图
import  matplotlib.pyplot as plt
from  matplotlib import  rcParams # 控制字体、
rcParams['font.family'] = 'SimHei' # 配置字体
# 画布大小
plt.figure(figsize=(10,5))
plt.plot(result['工单创建时间'],result['工单量'],
         label='产品A',marker='o',markersize=1,linestyle='--',linewidth=2,color='blue')
#添加图例
plt.legend(loc='upper left')

# 标题
plt.title('2025年销售工单量', color='red',fontsize=20)
#坐标标签
plt.xlabel('月份', fontsize=10)
plt.ylabel('工单量(个数)', fontsize=10 )

# 添加网格线, 透明性， 颜色， 虚线实线 配置  -  ，  --
plt.grid(axis='y',alpha=0.6,color='blue',linestyle='--')
# 设置刻度 字体大小
plt.xticks(rotation=45,fontsize=10)
plt.yticks(rotation=0,fontsize=10)

# 设置y 轴的 范围
# plt.ylim(0,100)

# 在每个数据点上显示数值
for x,y in zip(result['工单创建时间'],result['工单量']):
    plt.text(x,y,str(y),ha='center',va='bottom',fontsize=10)
# 自动优化排版
plt.tight_layout()
plt.show()
```



1. bar 柱状图

2. barh  条形图

3. pie 饼图

   ```python
   # 环形图 ,饼图，
   plt.figure(figsize=(10,5))
   things=['学习','娱乐','运动','睡觉','其他']
   times =[6,4,1,8,5]
   colors=['#66b3ff','#99ff99','#ffcc99','#ff9999','#ff4499'] # 配色
   explode=[0.1,0,0,0,0]
   plt.pie(times,labels=things,
           autopct='%1.1f%%', # 显示百分比用的
         #  startangle=90 ,# 调整初始画图的角度
           colors=colors, # 配置颜色
          # wedgeprops={'width':0.6 }, # 配置圆环的宽度
          # pctdistance=0.6 # 调整百分比位置
           explode=explode,
           shadow=True
           )
   plt.title('一天的时间分布')
   
   plt.show()
   ```

4. 散点图

   ```python
   import  random
   plt.figure(figsize=(10,8))
   
   # 要绘制的数据
   x=[]
   y=[]
   for i in  range(1000):
       tmp = random.uniform(0,10)
       x.append(tmp)
       temp2=2*tmp + random.gauss(0,2)
       y.append(temp2)
   plt.scatter(x,y,color='red',alpha=0.5,s=20)
   
   plt.show()
   ```

5. 箱线图

   ```python
   data = {
       '语文': [82, 85, 88, 70, 90, 76, 84, 83, 95],
       '数学': [75, 80, 79, 93, 88, 82, 87, 89, 92],
       '英语': [70, 72, 68, 65, 78, 80, 85, 90, 95]
   }
   plt.figure(figsize=(10,5))
   plt.boxplot(data.values(),tick_labels=data.keys())
   plt.title('各科成绩分布（箱线图）')
   plt.ylabel("分数")
   plt.grid(True,axis='y',linestyle='--',alpha=0.5)
   plt.show()
   ```

### seabom

```python
import  seaborn as sns
penguins = pd.read_csv('src/data/penguins.csv')
penguins.dropna(inplace=True)
penguins.head(5)

# 绘制直方图
#sns.histplot(data=penguins,x='bill_length_mm',kde=True)
# 绘制 缘长度的核密度估计图
#sns.kdeplot(data=penguins,x='bill_length_mm')
# 计数分布图
# sns.countplot(data=penguins,x='island')
# 散点图，绘制横轴为体重，纵轴为脚 长度的散点图，可通过hue 参数设置不同组别进行对比
sns.scatterplot(data=penguins,x='body_mass_g', y='flipper_length_mm',hue='sex')
```























# 正则表达式



| 元字符 | 描述                                                         |
| :----: | ------------------------------------------------------------ |
|   .    | 句号匹配任意单个字符除了换行符。                             |
|  [ ]   | 字符种类。匹配方括号内的任意字符。                           |
|  [^ ]  | 否定的字符种类。匹配除了方括号里的任意字符                   |
|   *    | 匹配 >=0 个重复的在 * 号之前的字符。                         |
|   +    | 匹配 >=1 个重复的 + 号前的字符。                             |
|   ?    | 标记 ? 之前的字符为可选。                                    |
| {n,m}  | 匹配 num 个大括号之前的字符或字符集 (n <= num <= m)。        |
| (xyz)  | 字符集，匹配与 xyz 完全相等的字符串。                        |
| &#124; | 或运算符，匹配符号前或后的字符。                             |
| &#92;  | 转义字符，用于匹配一些保留的字符 <code>[ ] ( ) { } . * + ? ^ $ \ &#124;</code> |
|   ^    | 从开始行开始匹配。                                           |
|   $    | 从末端开始匹配。                                             |

## 元字符

> 元字符不代表他们本身的字面意思，他们都有特殊的含义。一些元字符写在方括号中的时候有一些特殊的意思。以下是一些元字符的介绍：

### 点运算符   . 

> .   点号 匹配任意单个字符，但不匹配换行符。

<pre>
".ar" => The <a href="#learn-regex"><strong>car</strong></a> <a href="#learn-regex"><strong>par</strong></a>ked in the <a href="#learn-regex"><strong>gar</strong></a>age.
</pre>

### [] 字符集

> [ ]  字符种类。匹配方括号内的任意字符。
>
> 方括号用来指定一个字符集。在方括号中使用连字符来指定字符集的范围。在方括号中的字符集不关心顺序。

表达式 `[Tt]he` 匹配 `the` 和 `The`。

<pre>
"[Tt]he" => <a href="#learn-regex"><strong>The</strong></a> car parked in <a href="#learn-regex"><strong>the</strong></a> garage.
</pre>

### 否定的字符集

> [^ ]   否定的字符种类。匹配除了方括号里的任意字符
>
> 一般来说 `^` 表示一个字符串的开头，但它用在一个方括号的开头的时候，它表示这个字符集是否定的

例如，表达式 `[^c]ar` 匹配一个后面跟着 `ar` 的除了 `c` 的任意字符

<pre>
"[^c]ar" => The car <a href="#learn-regex"><strong>par</strong></a>ked in the <a href="#learn-regex"><strong>gar</strong></a>age.
</pre>

### 重复次数

匹配之前的字符，后面跟着元字符 `+`，`*` or `?` 的，用来指定匹配子模式的次数。这些元字符在不同的情况下有着不同的意思

#### `*` 号

> * 匹配 >=0 个重复的在 * 号之前的字符。

`*` 号匹配在 `*` 之前的字符出现 `大于等于0` 次

表达式 `a*` 匹配 0 或更多个以 a 开头的字符。表达式 `[a-z]*` 匹配一个行中所有以小写字母开头的字符串。

<pre>
"[a-z]*" => T<a href="#learn-regex"><strong>he</strong></a> <a href="#learn-regex"><strong>car</strong></a> <a href="#learn-regex"><strong>parked</strong></a> <a href="#learn-regex"><strong>in</strong></a> <a href="#learn-regex"><strong>the</strong></a> <a href="#learn-regex"><strong>garage</strong></a> #21.
</pre>

`*` 字符和 `.` 字符搭配可以匹配所有的字符 `.*`。

​      `*` 和表示匹配空格的符号 `\s` 连起来用，如表达式 `\s*cat\s*` 匹配 0 或更多个空格开头和 0 或更多个空格结尾的 cat 字符串。

<pre>
"\s*cat\s*" => The fat<a href="#learn-regex"><strong> cat </strong></a>sat on the con<a href="#learn-regex"><strong>cat</strong></a>enation.
</pre>

#### `+` 号

> `+` 号匹配 `+` 号之前的字符出现 >=1 次。

例如表达式 `c.+t` 匹配以首字母 `c` 开头以 `t` 结尾，中间跟着至少一个字符的字符串。

<pre>
"c.+t" => The fat <a href="#learn-regex"><strong>cat sat on the mat</strong></a>.
</pre>

####  `?` 号

> 在正则表达式中元字符 `?` 标记在符号前面的字符为可选，即出现 0 或 1 次

例如，表达式 `[T]?he` 匹配字符串 `he` 和 `The`。

<pre>
"[T]he" => <a href="#learn-regex"><strong>The</strong></a> car is parked in the garage.
</pre>

<pre>
"[T]?he" => <a href="#learn-regex"><strong>The</strong></a> car is parked in t<a href="#learn-regex"><strong>he</strong></a> garage.
</pre>

### `{}` 号

在正则表达式中 `{}` 是一个量词，常用来限定一个或一组字符可以重复出现的次数。
例如，表达式 `[0-9]{2,3}` 匹配最少 2 位最多 3 位 0~9 的数字。

<pre>
"[0-9]{2,3}" => The number was 9.<a href="#learn-regex"><strong>999</strong></a>7 but we rounded it off to <a href="#learn-regex"><strong>10</strong></a>.0.
</pre>



我们可以省略第二个参数。例如，`[0-9]{2,}` 匹配至少两位 0~9 的数字。

如果逗号也省略掉则表示重复固定的次数。例如，`[0-9]{3}` 匹配 3 位数字



<pre>
"[0-9]{2,}" => The number was 9.<a href="#learn-regex"><strong>9997</strong></a> but we rounded it off to <a href="#learn-regex"><strong>10</strong></a>.0.
</pre>

<pre>
"[0-9]{3}" => The number was 9.<a href="#learn-regex"><strong>999</strong></a>7 but we rounded it off to 10.0.
</pre>

### `(...)` 捕获组

> 特征标群是一组写在 `(...)` 中的子模式。`(...)` 中包含的内容将会被看成一个整体，和数学中小括号（ ）的作用相同

例如，表达式 `(ab)*` 匹配连续出现 0 或更多个 `ab`。
如果没有使用 `(...)` ，那么表达式 `ab*` 将匹配连续出现 0 或更多个 `b`。再比如之前说的 `{}` 是用来表示前面一个字符出现指定次数。但如果在 `{}` 前加上特征标群 `(...)` 则表示整个标群内的字符重复 N 次。我们还可以在 `()` 中用或字符 `|` 表示或。例如，`(c|g|p)ar` 匹配 `car` 或 `gar` 或 `par`.

<pre>
"(c|g|p)ar" => The <a href="#learn-regex"><strong>car</strong></a> is <a href="#learn-regex"><strong>par</strong></a>ked in the <a href="#learn-regex"><strong>gar</strong></a>age.
</pre>




请注意，特征标群不仅会匹配，而且会捕获，可以在宿主语言中被引用。
宿主语言可以是 Python 或 JavaScript 或几乎任何在函数定义中实现正则表达式的语言。

#### 非捕获组

非捕获组匹配字符但不捕获该组。 一个非捕获组由在括号 `（...）` 内的一个 `?` 后跟一个 `:` 表示。 例如，正则表达式 `(?:c|g|p)ar` 和 `(c|g|p)ar` 类似，可以匹配相同的字符，但不会创建捕获组。

<pre>
"(?:c|g|p)ar" => The <a href="#learn-regex"><strong>car</strong></a> is <a href="#learn-regex"><strong>par</strong></a>ked in the <a href="#learn-regex"><strong>gar</strong></a>age.
</pre>



非捕获组用于查找和替换功能，或与捕获组混合以在生成任何其他类型的输出的时候，不记录匹配的内容。
可参考 [4. 零宽度断言(前后预查)](#4-零宽度断言前后预查)。



### `|` 或运算符

或运算符就表示或，用作判断条件。

例如 `(T|t)he|car` 匹配 `(T|t)he` 或 `car`。

<pre>
"(T|t)he|car" => <a href="#learn-regex"><strong>The</strong></a> <a href="#learn-regex"><strong>car</strong></a> is parked in <a href="#learn-regex"><strong>the</strong></a> garage.
</pre>

### 转义特殊字符

反斜线 `\` 在表达式中用于转义紧跟其后的字符。
用于指定 `{ } [ ] / \ + * . $ ^ | ?` 这些特殊字符。
如果想要匹配这些特殊字符则要在其前面加上反斜线 `\`。

例如 `.` 是用来匹配除换行符外的所有字符的。如果想要匹配句子中的 `.` 则要写成 `\.`。
以下这个例子 `\.?` 是选择性匹配 `.`

<pre>
"(f|c|m)at\.?" => The <a href="#learn-regex"><strong>fat</strong></a> <a href="#learn-regex"><strong>cat</strong></a> sat on the <a href="#learn-regex"><strong>mat.</strong></a>
</pre>

### 锚点

在正则表达式中，想要匹配指定开头或结尾的字符串就要使用到锚点。`^` 指定开头，`$` 指定结尾。

#### `^` 号

^ 用来检查匹配的字符串是否在所匹配字符串的开头。

例如，在 `abc` 中使用表达式 `^a` 会得到结果 `a`。但如果使用 `^b` 将匹配不到任何结果。
因为字符串 `abc` 并不是以 b 开头。

例如，`^(T|t)he` 匹配以 `The` 或 `the` 开头的字符串。

<pre>
"(T|t)he" => <a href="#learn-regex"><strong>The</strong></a> car is parked in <a href="#learn-regex"><strong>the</strong></a> garage.
</pre>



#### `$` 号

同理于 `^` 号，`$` 号用来匹配字符是否是最后一个。

例如，`(at\.)$` 匹配以 `at.` 结尾的字符串。

<pre>
"(at\.)" => The fat c<a href="#learn-regex"><strong>at.</strong></a> s<a href="#learn-regex"><strong>at.</strong></a> on the m<a href="#learn-regex"><strong>at.</strong></a>
</pre>

<pre>
"(at\.)$" => The fat cat. sat. on the m<a href="#learn-regex"><strong>at.</strong></a>
</pre>

### 简写字符集

正则表达式提供一些常用的字符集简写。如下:



| 简写 | 描述                                               |
| :--: | -------------------------------------------------- |
|  .   | 除换行符外的所有字符                               |
|  \w  | 匹配所有字母数字，等同于 `[a-zA-Z0-9_]`            |
|  \W  | 匹配所有非字母数字，即符号，等同于： `[^\w]`       |
|  \d  | 匹配数字： `[0-9]`                                 |
|  \D  | 匹配非数字： `[^\d]`                               |
|  \s  | 匹配所有空格字符，等同于： `[\t\n\f\r\p{Z}]`       |
|  \S  | 匹配所有非空格字符： `[^\s]`                       |
|  \f  | 匹配一个换页符                                     |
|  \n  | 匹配一个换行符                                     |
|  \r  | 匹配一个回车符                                     |
|  \t  | 匹配一个制表符                                     |
|  \v  | 匹配一个垂直制表符                                 |
|  \p  | 匹配 CR/LF（等同于 `\r\n`），用来匹配 DOS 行终止符 |

### 零宽度断言（前后预查）

先行断言和后发断言（合称 lookaround）都属于**非捕获组**（用于匹配模式，但不包括在匹配列表中）。当我们需要一个模式的前面或后面有另一个特定的模式时，就可以使用它们。

例如，我们希望从下面的输入字符串 `$4.44` 和 `$10.88` 中获得所有以 `$` 字符开头的数字，我们将使用以下的正则表达式 `(?<=\$)[0-9\.]*`。意思是：获取所有包含 `.` 并且前面是 `$` 的数字。

零宽度断言如下：

| 符号 | 描述            |
| :--: | --------------- |
|  ?=  | 正先行断言-存在 |
|  ?!  | 负先行断言-排除 |
| ?<=  | 正后发断言-存在 |
| ?<!  | 负后发断言-排除 |

#### 4.1 `?=...` 正先行断言

`?=...` 正先行断言，表示第一部分表达式之后必须跟着 `?=...` 定义的表达式（正先行断言）。

返回结果只包含满足匹配条件的第一部分表达式。
定义一个正先行断言要使用 `()`。在括号内部使用一个问号和等号： `(?=...)`。

正先行断言的内容写在括号中的等号后面。
例如，表达式 `(T|t)he(?=\sfat)` 匹配 `The` 和 `the`，在括号中我们又定义了正先行断言 `(?=\sfat)` ，即 `The` 和 `the` 后面紧跟着 `(空格)fat`。

<pre>
"(T|t)he(?=\sfat)" => <a href="#learn-regex"><strong>The</strong></a> fat cat sat on the mat.
</pre>




#### 4.2 `?!...` 负先行断言

负先行断言 `?!` 用于筛选所有匹配结果，筛选条件为其后 不跟随着断言中定义的格式。
`正先行断言`  定义和 `负先行断言` 一样，区别就是 `=` 替换成 `!` 也就是 `(?!...)`。

表达式 `(T|t)he(?!\sfat)` 匹配 `The` 和 `the`，且其后不跟着 `(空格)fat`。

<pre>
"(T|t)he(?!\sfat)" => The fat cat sat on <a href="#learn-regex"><strong>the</strong></a> mat.
</pre>




#### 4.3 `?<= ...` 正后发断言

正后发断言记作 `(?<=...)`，用于筛选所有匹配结果，筛选条件为 其前跟随着断言中定义的格式。
例如，表达式 `(?<=(T|t)he\s)(fat|mat)` 匹配 `fat` 和 `mat`，且其前跟着 `The` 或 `the`。

<pre>
"(?<=(T|t)he\s)(fat|mat)" => The <a href="#learn-regex"><strong>fat</strong></a> cat sat on the <a href="#learn-regex"><strong>mat</strong></a>.
</pre>




#### 4.4 `?<!...` 负后发断言

负后发断言记作 `(?<!...)`，用于筛选所有匹配结果，筛选条件为 其前不跟随着断言中定义的格式。
例如，表达式 `(?<!(T|t)he\s)(cat)` 匹配 `cat`，且其前不跟着 `The` 或 `the`。

<pre>
"(?&lt;!(T|t)he\s)(cat)" => The cat sat on <a href="#learn-regex"><strong>cat</strong></a>.
</pre>

## 5. 标志

标志也叫模式修正符，因为它可以用来修改表达式的搜索结果。
这些标志可以任意的组合使用，它也是整个正则表达式的一部分。

| 标志 | 描述                                                  |
| :--: | ----------------------------------------------------- |
|  i   | 忽略大小写。                                          |
|  g   | 全局搜索。                                            |
|  m   | 多行修饰符：锚点元字符 `^` `$` 工作范围在每行的起始。 |

### 5.1 忽略大小写 (Case Insensitive)

修饰语 `i` 用于忽略大小写。
例如，表达式 `/The/gi` 表示在全局搜索 `The`，在后面的 `i` 将其条件修改为忽略大小写，则变成搜索 `the` 和 `The`，`g` 表示全局搜索。

<pre>
"The" => <a href="#learn-regex"><strong>The</strong></a> fat cat sat on the mat.
</pre>




<pre>
"/The/gi" => <a href="#learn-regex"><strong>The</strong></a> fat cat sat on <a href="#learn-regex"><strong>the</strong></a> mat.
</pre>



### 5.2 全局搜索 (Global search)

修饰符 `g` 常用于执行一个全局搜索匹配，即（不仅仅返回第一个匹配的，而是返回全部）。
例如，表达式 `/.(at)/g` 表示搜索 任意字符（除了换行）+ `at`，并返回全部结果。

<pre>
"/.(at)/" => The <a href="#learn-regex"><strong>fat</strong></a> cat sat on the mat.
</pre>




<pre>
"/.(at)/g" => The <a href="#learn-regex"><strong>fat</strong></a> <a href="#learn-regex"><strong>cat</strong></a> <a href="#learn-regex"><strong>sat</strong></a> on the <a href="#learn-regex"><strong>mat</strong></a>.
</pre>




### 5.3 多行修饰符

多行修饰符 `m` 常用于执行一个多行匹配。

像之前介绍的 `(^,$)` 用于检查格式是否是在待检测字符串的开头或结尾。但我们如果想要它在每行的开头和结尾生效，我们需要用到多行修饰符 `m`。

例如，表达式 `/at(.)?$/gm` 表示小写字符 `a` 后跟小写字符 `t` ，末尾可选除换行符外任意字符。根据 `m` 修饰符，现在表达式匹配每行的结尾。

<pre>
"/.at(.)?$/" => The fat
                cat sat
                on the <a href="#learn-regex"><strong>mat.</strong></a>
</pre>




<pre>
"/.at(.)?$/gm" => The <a href="#learn-regex"><strong>fat</strong></a>
                  cat <a href="#learn-regex"><strong>sat</strong></a>
                  on the <a href="#learn-regex"><strong>mat.</strong></a>
</pre>



## 6. 贪婪匹配与惰性匹配

正则表达式默认采用贪婪匹配模式，在该模式下意味着会匹配尽可能长的子串。我们可以使用 `?` 将贪婪匹配模式转化为惰性匹配模式。

<pre>
"/(.*at)/" => <a href="#learn-regex"><strong>The fat cat sat on the mat</strong></a>. </pre>




# 网络爬虫

## 基础使用

### 请求库基本使用

```python
import requests
```

### 请求头

| 字段       | 说明                             |
| ---------- | -------------------------------- |
| User-Agent | 浏览器的用户代理，标识客户端类型 |
| Cookie     | 保存用户状态信息（如登录凭证）   |
| Referer    | 页面跳转来源，用于防盗链         |

```python
ua = fake_useragent.UserAgent()
ua = ua.random

headers = {
    'User-Agent': ua,
    'Cookie': 'name=value; sessionid=xxx',
    'Referer': 'https://example.com'
}
response = requests.get(url, headers=headers)
```

### 字符编码转换

| 方向        | 方法       |
| :---------- | :--------- |
| str → bytes | `encode()` |
| bytes → str | `decode()` |

```python
text = "Hello"
byte_data = text.encode('utf-8')   # str → bytes
str_data = byte_data.decode('utf-8')  # bytes → str
```

### IP 代理（Proxy）

> 当目标网站封锁了你的公网 IP 时，可以使用代理绕过限制。

```python
proxies = {
    'http': 'http://10.10.10.1:3210',
    'https': 'https://10.10.10.1:3210'
}
response = requests.get(url, proxies=proxies)
```

### 其他常用参数

| 参数              | 说明                                 | 示例                                        |
| :---------------- | :----------------------------------- | :------------------------------------------ |
| `json`            | 发送 JSON 格式数据                   | `requests.post(url, json={"key": "value"})` |
| `allow_redirects` | 是否允许重定向，默认 True            | `allow_redirects=False`                     |
| `verify`          | 是否验证 SSL 证书，默认 True         | `verify=False`（跳过证书验证）              |
| `timeout`         | 请求超时时间（秒）                   | `timeout=3`                                 |
| `retrying`        | 失败重试机制（需安装 retrying 模块） | 见下方                                      |

重试机制（retrying）

```bash
pip install retrying
```

````python
from retrying import retry

@retry(stop_max_attempt_number=3)  # 最多重试3次
def fetch(url):
    return requests.get(url, timeout=2)
````

xpath

> XPath  即 XML 路径语言，最初它主要在xml 文档中查找需要的信息，而现在它也适用于HTML 文档的搜索，他可以轻松的选择出想要的数据
>
> 

#### xpath 节点

> 每个标签我们都称之为节点，其中最顶层的节点称为 根节点

通过lxml 库

1.  安装： pip install  lxml

2. ````python
   from lxml import etree
   
   # 转换字符串为 element
   html = etree.HTML(text)
   
   # 节点解析
   element = html.xpath(xpath 语法)
   ````

3. 语法

   

   | 表达式               | 描述                                                     |
   | :------------------- | :------------------------------------------------------- |
   | nodename             | 选中该元素                                               |
   | /                    | 从根节点选取，或者是元素和元素间的过渡                   |
   | **//**               | 从匹配选择的当前节点选择文档中的节点，而不考虑它们的位置 |
   | .                    | 选取当前节点                                             |
   | ..                   | 选取当前节点的父节点                                     |
   | @                    | 选取属性                                                 |
   | text()               | 选取文本                                                 |
   | [@attribute='value'] | 匹配具有指定属性值的元素                                 |



jsonpath

1. 安装 ： pip install jsonpath

2. 使用

   ````python
   impport jsonpath
   
   info ={}
   
   # 节点提取
   ret = jsonpath.jsonpath(info,jsonpath 表达式)
   ````

3. | 语法命令 | 语法描述                                         |
   | :------- | :----------------------------------------------- |
   | $        | json数据的根节点                                 |
   | @        | json数据的当前节点                               |
   | . 或 []  | 获取当前节点的子节点                             |
   | ..       | 选取任意位置下符合条件的数据，用于跨界点获取数据 |
   | *        | 获取当前节点下的所有元素                         |
   | []       | 迭代器标示，用于选取数组下标                     |
   | [.]      | 迭代器中可以输入多个索引值来选择数据             |
   | ?()      | 可以进行过滤操作                                 |
   | 0        | 支持表达式计算                                   |

## 存储

#### excle 存储

1.  操作 excel:  安装 ： pip install openpyxl

2. 基本使用

   ```python
   from openpyxl import Workbook
   
   # 创建工作簿
   wb = Workbook()
   
   # 创建工作表
   sh = wb.create_sheet('表名称')
   
   # 保存
   
   wb.save('xxx.xlsx')
   
   ```

   - ​    读取 文件： 

       ```python
       
       import  openpyxl
       incidnets =openpyxl.load_workbook('incident.xlsx')
       persion=incidnets['persion']
       print(persion)
       rows1 = persion.rows
       print(rows1)
       for row in rows1:
           for cell in row:
               print(cell.value)
       ```

   -  写入文件：

     ````python
     file_path ='hello.xlsx'
     workbook = openpyxl.load_workbook(file_path)
     students = workbook['teacher']
     data =[
         ["序号","姓名","年龄"],
         ["1","yangkaihu","29"],
         ["2","shiyunchun","21"],
         ["3","woaini","shiyunchun"]
     ]
     for  row in data:
         students.append(row)
     workbook.save(file_path)
     ````

```python
from lxml import  etree
import  requests
import  fake_useragent
from  openpyxl  import  Workbook
ua= fake_useragent.UserAgent()
ua = ua.random


url ='https://movie.douban.com/top250'
headers={
   'user-agent': ua
}

resp = requests.get(url,headers=headers)
html= resp.text

tree = etree.HTML(html)

li_list = tree.xpath('//ol[@class="grid_view"]/li')

wb= Workbook()
student=wb.create_sheet('students')
student.append(['序列','名称','评分'])

for i,li  in  enumerate(li_list):
    title = li.xpath('./div/div[2]/div/a/span/text()')[0]
    score = li.xpath('./div[@class="item"]/div[2]/div[2]/div/span[2]/text()')[0]
    student.append([i+1,title,score])
wb.save('students.xls')

print("保存成功")
```



#### csv 存储

写入

```python
import csv
headers =[]
rows =[]


# 打开文件
with open('test.csv','w',newline='') as f:
    w_file=csv.writer(f)
    # 写入头部数据 =》 字段
    w_file.writerow(headers)
    # 血还写入数据
    #for row in rows:
     #   w_file.writerow(row)
        # 或者批量写入
    w_file.writerows(rows)
```



#### mongo 存储

1.  下载mongodb 数据库 :   [下载]()   

2.   下载库： pip install pymongo

3.  基础指令

    -   查询数据库： show dbs
    -   使用数据库:     use 库名
    -   查看集合：   show table/show collections
    -   查看集合数据： db.表.find()
    -   删除数据：  db.表.deleteOne(查询条件)
    -   修改数据： db.表.updateOne(查询条件,{“$set”:{字段：值}})
    -   删除集合： db.表.drop()

    ```sh
    use admin
    db.createUser({
      user: "root",
      pwd: "123456",
      roles: [ { role: "root", db: "admin" } ]
    })
    ```

4.  修改配置文件开启验证

    -   找到 MongoDB 的配置文件（通常为 `mongod.conf`）。

    ​                   在文件中添加 `security` 属性并开启 `authorization`：

    yaml

    ```
    security:
      authorization: "enabled"
    ```

```python
import pymongo

client =pymongo.MongoClient("localhost",27017)

db= client["students"]
collection = db["python"]

student ={'id':'20170101','name':'Jrodan','age':20,'gender':'male'}
result =collection.insert_one(student)
```

1.  增： `insertOne(document)` ：   一条

   -    `insertMany([document1, document2, ...])`   批量插入  ，或者多条（使用  数组字典）

     ```python
     db.users.insertMany([
       { name: "李四", age: 32, email: "lisi@example.com" },
       { name: "王五", age: 25, email: "wangwu@example.com" }
     ])
     ```

     

2. 查： `find(filter, projection)`   ： 返回的是游标，`for` 循环、`list()` 转换 进行迭代

   -   `findOne(filter, projection)` ： 只返回第一条匹配的文档

   - | 操作符                             | 含义                   | 示例                                         |
     | :--------------------------------- | :--------------------- | :------------------------------------------- |
     | `{ field: value }`                 | 等于                   | `{ age: 28 }`                                |
     | `{ field: { $gt: value } }`        | 大于（greater than）   | `{ age: { $gt: 25 } }`                       |
     | `{ field: { $lt: value } }`        | 小于                   | `{ age: { $lt: 30 } }`                       |
     | `{ field: { $in: [val1, val2] } }` | 在数组中               | `{ age: { $in: [25, 28] } }`                 |
     | `{ $and: [条件1, 条件2] }`         | 逻辑与（可简写为逗号） | `{ age: { $gt: 20 }, name: "张三" }`         |
     | `{ $or: [条件1, 条件2] }`          | 逻辑或                 | `{ $or: [ { age: 25 }, { name: "李四" } ] }` |

   - ```python
     // 查询所有年龄大于25的用户，只返回 name 和 age 字段（不返回 _id）
     db.users.find(
       { age: { $gt: 25 } },
       { name: 1, age: 1, _id: 0 }
     )
     ```

   - 其他常用修饰方法（链式调用）：

     - `.sort({ age: 1 })` → 年龄升序（-1 降序）
     - `.limit(5)` → 只取前 5 条
     - `.skip(2)` → 跳过前 2 条

3. 改： `updateOne(filter, update, options) `  更新第一条匹配的文档

   -  `updateMany(filter, update, options)` 更新所有匹配的文档

      

   - | 操作符   | 作用                           | 示例                                  |
     | :------- | :----------------------------- | :------------------------------------ |
     | `$set`   | 设置字段的值（若不存在则新增） | `{ $set: { age: 30, city: "北京" } }` |
     | `$inc`   | 数值增加（可正可负）           | `{ $inc: { age: 1 } }` → 年龄+1       |
     | `$unset` | 删除字段                       | `{ $unset: { tempField: "" } }`       |
     | `$push`  | 向数组字段添加元素             | `{ $push: { hobbies: "游泳" } }`      |

   - ````python
     // 将张三的年龄改为29，并添加城市字段
     db.users.updateOne(
       { name: "张三" },
       { $set: { age: 29, city: "上海" } }
     )
     
     // 将所有年龄大于30的用户，年龄增加1岁
     db.users.updateMany(
       { age: { $gt: 30 } },
       { $inc: { age: 1 } }
     )
     
     // 若找不到符合条件的文档，则插入新文档（upsert）
     db.users.updateOne(
       { name: "赵六" },
       { $set: { name: "赵六", age: 22 } },
       { upsert: true }
     )
     ````

总结理解要点

1. **基本结构**：`db.集合名.方法(条件, 数据/选项)`
   - 条件用 `{ 字段: 值 }` 或 `{ 字段: { 操作符: 值 } }`
   - 更新时使用 `{ $操作符: { 字段: 值 } }`
2. **操作符前缀**：条件中的 `$gt`、`$in` 等是查询操作符；更新中的 `$set`、`$inc` 是更新操作符。
3. **空条件**：`db.users.find({})` 表示查询所有文档。
4. **返回控制**：使用 `projection` 参数或 `sort()`、`limit()` 等辅助方法。

掌握了这些，MongoDB 的 CRUD 就变得非常直观。建议你在 MongoDB Shell 或 Compass 中亲手执行上面的例子，会更容易内化。





## 并发爬虫

1. . 时间维度：总耗时 ≈ 最慢的那个，而不是总和

     这是并发最硬核的“外在现象”。假设有 3 个任务，分别耗时 2秒、3秒、1秒：

   - **同步（串行）现象**：总耗时 = 2 + 3 + 1 = **6秒**（排队执行）。
   - **异步（并发）现象**：总耗时 ≈ **3秒**（取最大值）。

   ```python
   import asyncio
   import time
   
   async def task(name, delay):
       start = time.time()
       print(f"[{time.strftime('%X')}] {name} 开始，需要 {delay}s")
       await asyncio.sleep(delay)  # 模拟等待网络/IO
       print(f"[{time.strftime('%X')}] {name} 结束")
       return delay
   
   async def main():
       # 并发执行三个任务
       results = await asyncio.gather(
           task("A", 2),
           task("B", 3),
           task("C", 1)
       )
       print(f"总耗时: {time.time() - start_time:.1f}秒")
   
   start_time = time.time()
   asyncio.run(main())
   
   # 输出现象（注意看时间戳）：
   # [14:00:01] A 开始，需要 2s
   # [14:00:01] B 开始，需要 3s
   # [14:00:01] C 开始，需要 1s  <--- 三者在同一秒内全部“出发”
   # [14:00:02] C 结束           <--- 1秒后 C 先回来
   # [14:00:03] A 结束           <--- 2秒后 A 回来
   # [14:00:04] B 结束           <--- 3秒后 B 回来
   # 总耗时: 3.0秒
   ```

   **现象解读**：虽然 B 耗时最长，但 A 和 C 并没有“排队等” B 结束，而是各自睡各自的觉。总时间被压缩到了 3 秒。

   

2. 日志维度：打印语句是“交错”的，不是“块状”的

   如果你在协程内部加多个打印点，并发的现象就是日志**像编织毛衣一样交错出现**。

   - **同步现象**：`A开始 -> A结束 -> B开始 -> B结束`（完整的块）。
   - **并发现象**：`A开始 -> B开始 -> C开始 -> A进行中 -> C结束 -> B进行中 -> A结束`（乱序、穿插）。

   这是因为当任务 A 执行到 `await` 时，它立刻“挂起”自己，事件循环马上切去执行任务 B。宏观上看，CPU 并没有闲着。

   

3. 底层调度现象：非抢占式 + 主动让权

   - **不是“并行”**：除非你用多进程，否则 Python 因为 GIL（全局解释器锁）的存在，**物理上绝对没有两行 Python 代码在同时运行**。
   - **是“协作式多任务”**：并发现象的底层是**任务主动交出控制权**。只有当你写了 `await`（比如 `await asyncio.sleep()`、`await response.text()`），当前任务才会主动告诉事件循环：“我在等数据，你先去跑别的任务”。



**总结一句话**：
Python 异步并发的现象就是——**任务们在同一个线程里“接力跑”，谁遇到 `await` 谁就下场休息换下一个上，宏观上所有任务都在往前推进，微观上 CPU 一刻都没停地在轮换调度。**



### 协程基本概念

简单来说，协程（Coroutine）是一种轻量级的并发单元。你可以把它理解成一个可以暂停和恢复的函数。

- **定义**：使用 `async def` 定义的函数是协程函数，调用它会返回一个协程对象，而**不会立即执行**。
- **执行**：需要使用 `await` 关键字来“等待”一个协程执行完毕并获取结果

要运行协程，需要一个**事件循环（Event Loop）** 来调度和管理所有协程。`asyncio` 库提供了几种方式：

1. **`asyncio.run()`：最顶层的入口**

2. **`await`：在一个协程中调用另一个**  

   ```python
   import asyncio
   async def say_after(delay, what):
       await asyncio.sleep(delay)
       print(what)
   
   async def main():
       # 顺序执行，先打印 "hello"，1秒后打印 "world"
       await say_after(1, 'hello')
       await say_after(1, 'world')
   
   asyncio.run(main())
   ```

`await` 是顺序执行的。要实现并发，需要将协程包装成**任务（Task）**。也就是说不想等待就使用  await

1. **`asyncio.create_task()`：创建任务**  ,此函数会立即调度协程在后台运行

2. **`asyncio.gather()`：并发执行并收集结果** , 这是一个更便捷的方式，可以同时运行多个协程或任务，并等待所有完成

3. 推荐步骤： 

   ```python
   import asyncio
       
   async def test():
       print("hello world")
       
   async def main():
       # 创建任务对象
       task = asyncio.create_task(test())
       # 执行任务
       await task
       
   # 运行事件循环
   asyncio.run(main)
   ```

   

### 并发控制 和异步请求

- 安装异步请求： pip install aiohttp
  - aiohttp 异步请求发送
  - aiohttp 异步文件处理



```python
from aiohttp import ClientSession

sem= asyncio.Semaphore(2)

async with ClientSession as session:
    async with session.get(url,headers=headers) as session:
        text = await session.text()
```



## scrapy 框架

1.  创建项目： scrapy startproject  项目名
2.  创建爬虫：
   - 切换到spiders 目录
   - 创建爬虫： scrapy genspider 爬虫名称  www.baidu.com
3. 运行爬虫： scrapy crawl  文件名







# FastAPI

## ORM 对象关系映射

1.  安装数据驱动：    

   ```txt
   # 安装驱动
   sqlalchemy[asyncio]==2.0.36
   aiomysql==0.2.0
   ```

2. 创建数据库引擎，使用create_async_engine 创建异步引擎

   ```python
   from sqlalchemy.ext.asyncio import  create_async_engine
   
   ASYNC_DATABASE_URL="mysql+aiomysql://root:1234@192.168.100.101:3306/fastapi_db?charset=utf8"
   # 创建异步引擎
   async_engine=create_async_engine(
       ASYNC_DATABASE_URL,
       echo=True,
       pool_size=10, # 设置连接池活跃的连接数
       max_overflow=20 # 允许额外的连接数
   )
   ```

3. 定于模型类

   -  基类，继承DeclaraiveBase (包含通用属性和字段的映射)
   - 定义数据库表对应的模型类
     -  Mapped:  在 SQLAlchemy 2.0 的声明式映射中，Mapped 是一个类型提示（Type Hint）泛型类，用于标注模型类中属性所对应的数据库列的类型 
     - mapped_column:  则是 数据库字段对应的列说明

   ```python
   from sqlalchemy import DateTime, func, String, Float
   from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column
   
   
   # 定义模型基类
   class Base(DeclarativeBase):
       create_time: Mapped[datetime]= mapped_column(DateTime,insert_default=func.now(),default=func.now,comment="创建时间")
       update_time: Mapped[datetime]= mapped_column(DateTime,insert_default=func.now(),default=func.now,comment="更新时间")
   
   
   class Book(Base):
       __tablename__="book"
   
       id:Mapped[int]=mapped_column(primary_key=True,comment='数据id')
       bookname:Mapped[str]=mapped_column(String(255),comment='书名')
       author:Mapped[str]=mapped_column(String(255),comment='作者')
       price:Mapped[float]=mapped_column(Float,comment='价格')
       publisher:Mapped[float]=mapped_column(String(255),comment='出版社')
   
       
       
       
   # 创建会话工厂
   AsyncSessionLocal=async_sessionmaker(
       bind=async_engine, # 绑定会话引擎
       class_=AsyncSession, # 指定会话类
       expire_on_commit=False # 提交会话不过期，不会重新查询数据库
   )
   
   
   async def get_database():
       async with AsyncSessionLocal() as session:
           try:
               yield session
               await session.commit()
           except Exception:
               await session.rollback()
               raise
           # 无需 finally，async with 退出时自动 close ,这样逻辑更清晰，避免双重关闭
   
   
   
   ```

4.  在api 启动的时候建表

   ```python
   async def create_table():
       async with async_engine.begin() as conn:
           await conn.run_sync(Base.metadata.create_all) # Base 模型的元素据创建
   
   @app.on_event("startup")
   async def startup_event():
       await  create_table()
       
   
   ```
   
   

## 在路由中使用ORM

```python

@app.get("/book/books")
async def get_book_list(db: AsyncSession = Depends(get_database)):
    result = await db.execute(select(Book))
    book= result.scalars().all()
    return book

```

## Pydantic

> Pydantic 是 FastAPI 的“数据核心”，负责所有数据的**验证**、**转换**和**序列化**。它的核心逻辑由 Rust 编写，因此具备极高的性能。
>
> 它最关键的思路是：**你只需要用 Python 的类型注解（Type Hints）声明数据应有的“形状”，Pydantic 就会在运行时自动保证 incoming 的数据符合这个形状**

### 核心基石：BaseModel

在 Pydantic 中，所有数据模型都通过继承 `BaseModel` 来定义， 类似于Java 中的 DTO， 对前端输入的参数进行接收并转换给后端处理

```python
from pydantic import BaseModel

class User(BaseModel):
    id: int
    name: str = "Jane Doe"  # 有默认值，为可选字段
    email: str | None = None  # 明确允许为 None，也是可选字段
```

### 进阶约束：Field 与类型复用

> 当简单的类型注解不足以满足需求时，可以使用 `Field` 函数来添加额外的验证规则

```python
from pydantic import BaseModel, Field

class Product(BaseModel):
    name: str = Field(min_length=1, max_length=100)  # 长度限制
    price: float = Field(gt=0, le=9999.99)           # 数值范围
    sku: str = Field(pattern=r"^[A-Z]{2,4}-\d{4,8}$") # 正则表达式[reference:11]
```

### 施加严苛规则：配置 (ConfigDict)

> 通过 `model_config` 可以全局控制模型行为，例如开启**严格模式**，禁止自动类型转换

```python
from pydantic import BaseModel, ConfigDict

class StrictUser(BaseModel):
    model_config = ConfigDict(strict=True)  # 所有字段开启严格模式[reference:16]
    id: int
    name: str
```

### 自定义逻辑：验证器 (Validators)

> 当内置规则无法满足复杂业务逻辑时，可以编写自定义验证器

#### .1 字段验证器 (`@field_validator`)

作用于单个字段，在内部验证之后运行 (`mode='after'`，为默认模式)

```python
from pydantic import BaseModel, field_validator

class User(BaseModel):
    name: str
    age: int

    @field_validator('name')
    def name_must_contain_space(cls, v: str) -> str:
        if ' ' not in v:
            raise ValueError('姓名必须包含空格')
        return v.title()  # 返回转换后的值
```

#### 2. 模型验证器 (`@model_validator`)

> 作用于整个模型，常用于校验字段间的依赖关系

```python
from pydantic import BaseModel, model_validator

class Order(BaseModel):
    quantity: int
    price: float

    @model_validator(mode='after')
    def check_total(self) -> 'Order':
        if self.quantity * self.price > 1000:
            raise ValueError('订单总价不能超过1000元')
        return self
```

### 序列化与控制

> Pydantic 模型可以方便地转换为字典或 JSON 格式

```python
user = User(id=1, name="John Doe")
print(user.model_dump())      # 输出字典: {'id': 1, 'name': 'John Doe'}
print(user.model_dump_json()) # 输出 JSON 字符串
```





























#  (Toutiao News)

一个基于 FastAPI 和 SQLAlchemy 构建的现代化新闻系统，支持用户注册登录、新闻浏览、收藏和历史记录等功能。

##  1-1 项目概述

这是一个仿今日头条的新闻系统后端API服务，采用异步Python框架FastAPI开发，使用MySQL作为数据库存储，通过SQLAlchemy ORM进行数据访问。系统提供完整的用户管理、新闻浏览、收藏和历史记录功能。

##  1-2 技术栈

- 后端框架: FastAPI
- 数据库: MySQL
- ORM: SQLAlchemy (异步)
- 数据库驱动: aiomysql
- 密码加密: passlib + bcrypt
- 缓存系统: Redis
- 异步支持: Python asyncio



## 动态路径构建

### 一般方式

```markdown
根据你的项目结构，BaseConfig.py 位于 app/config/ 目录下，而 .env 文件在项目根目录（与 app/、main.py 同级）。因此，在 BaseConfig.py 中动态构建 .env 绝对路径的正确写法是：

# 当前文件: 项目根目录/app/config/BaseConfig.py
# 向上回溯 3 级到达项目根目录
# 一般方式如下即可拿到
BASE_DIR = Path(__file__).resolve().parent.parent.parent

项目根目录/                    ← BASE_DIR (第三次 .parent)
├── app/                       ← 第二次 .parent
│   └── config/                ← 第一次 .parent
│       └── BaseConfig.py      ← __file__
├── .env
└── main.py

Path(__file__).resolve() → C:\Users\yangkaih\...\项目根目录\app\config\BaseConfig.py

.parent 一次 → ...\项目根目录\app\config

.parent 两次 → ...\项目根目录\app

.parent 三次 → ...\项目根目录
```

### 动态构建方式

```python
from pathlib import Path

def find_env_file(start_path: Path) -> Path:
    # 从当前目录开始，向上逐级查找
    for parent in [start_path] + list(start_path.parents):
        env_path = parent / ".env"
        if env_path.exists():
            return env_path
    raise FileNotFoundError(".env not found")

# 使用示例
BASE_DIR = find_env_file(Path(__file__).resolve()).parent
print(BASE_DIR)   # 应该输出项目根目录
```

假设你的 `FindPath.py` 路径是：`C:\Users\yangkaihu\PycharmProjects\worker-wiki\app\tools\FindPath.py`

那么 `start_path = Path(__file__).resolve()` 就是：`C:\Users\yangkaihu\PycharmProjects\worker-wiki\app\tools`

这行代码的核心目的是：**构造一个“从当前目录开始，逐级向上到根目录”的所有目录列表，然后依次遍历它们**

1. #### `[start_path]` —— 当前目录

   - 这是一个**列表**，里面只有一个元素：起始目录。
   - 结果：`[C:\...\worker-wiki\app\tools]`
   - **作用**：确保**先检查脚本所在的当前目录**下有没有 `.env`。

2. #### `start_path.parents` —— 所有父目录（迭代器）

   -  `parents` 是 `pathlib` 的内置属性，它是一个**生成器**，可以**无限向上**生成父目录，直到磁盘根目录
   - 遍历它等同于：
     - 第1次：`C:\...\worker-wiki\app`
     - 第2次：`C:\...\worker-wiki`
     - 第3次：`C:\...`
     - 第4次：`C:\`
     - （再往上就没有了）

3. #### `list(start_path.parents)` —— 将父目录转为列

   - 因为 `start_path.parents` 是生成器，不能直接用 `+` 和列表拼接，所以先用 `list()` 把它“展开”成一个列表。

   - 结果（假设到盘符根目录为止）：

     ```python
     [
         C:\...\worker-wiki\app,   # 父目录1
         C:\...\worker-wiki,       # 父目录2
         C:\Users\yangkaihu\PycharmProjects,  # 父目录3
         ... (直到 C:\) 
     ]
     ```

4. #### `[start_path] + list(start_path.parents)` —— 合并列表

   - 用 `+` 把当前目录和所有父目录拼接成**一个完整的列表**。

   - 最终得到的 `parent` 遍历顺序：

     ```txt
     1️⃣ C:\...\worker-wiki\app\tools        (先找当前目录)
     2️⃣ C:\...\worker-wiki\app              (再找上一级)
     3️⃣ C:\...\worker-wiki                  (再找上上级) ← 你的 .env 在这里
     4️⃣ C:\...\PycharmProjects
     5️⃣ C:\Users\yangkaihu
     6️⃣ C:\Users
     7️⃣ C:\
     ```

     ### 为什么要写成 `[start_path] + list(...)`，而不是直接 `for parent in start_path.parents`？

     因为你的查找逻辑是**“先查当前，再查父级”**。如果直接遍历 `start_path.parents`，它会**跳过当前目录**，直接从父目录开始找。这会导致如果 `.env` 恰好和脚本在同一目录，反而找不到。

     所以这行代码的潜台词是：**“别漏掉我自己所在的文件夹，从我开始，全家往上挨个找一遍！**

一个小优化（如果你在意性能）

虽然目录层级通常不深，但如果你追求更优雅的写法，可以用 `itertools.chain` 避免生成临时列表：

```python
from itertools import chain

for parent in chain([start_path], start_path.parents):
    # 这样不用把 parents 全部转成 list，内存更省
```

但在实际项目中，目录层级最多几十层，`list()` 的写法足够清晰且高效，完全没问题。







# 搭建系统资源管理监控

### 第一步：安装grafana prometheus及node_exporter

下载RPM包（请以官网最新链接为准）

wget https://dl.grafana.com/grafana/release/13.1.3/grafana_13.1.3_31135815010_linux_amd64.rpm

安装

sudo yum install -y grafana_13.1.3_31135815010_linux_amd64.rpm



安装完成后，通过系统服务启动Grafana，并设置为开机自启

```sh
# 修改grafana 的基本配置信息

vim /etc/grafana/grafan.ini

.....

[users]
allow_sign_up = true            # ✅ 允许注册
allow_org_create = true         # ✅ 允许创建组织
auto_assign_org = true          # ✅ 自动分配组织
auto_assign_org_id = 1
auto_assign_org_role = Viewer
login_hint = email or username  # ✅ 提示用户可用邮箱登录
password_hint = password
default_theme = dark            # ✅ 暗色主题

[security]
admin_user = admin
admin_password = admin
admin_email = admin@yeah.net    # ✅ 已配置

[server]
# The http port to use
http_port = 8848  # ✅ 建议 重新设置一个端口号访问

# 启动Grafana服务
sudo systemctl start grafana-server

# 设置开机自启
sudo systemctl enable grafana-server

# 查看服务状态
sudo systemctl status grafana-server
```

开通防火墙： firewall-cmd –zone=public –add-port=8848/tcp –permanet

服务启动后，默认端口3000，在浏览器访问 `http://<你的服务器IP>:3000`，使用默认账号密码 `admin/admin` 登录，首次登录会强制修改密码



Grafana 本身不存储数据，需要连接一个数据源来获取监控指标。对于 Linux 服务器资源监控，最经典的组合是 **Grafana + Prometheus + Node Exporter**

- **部署 Prometheus 和 Node Exporter**：在需要监控的服务器上部署 Node Exporter（默认端口 9100），它会采集 CPU、内存、磁盘等数据。然后配置 Prometheus 去抓取 Node Exporter 的数据。

     

##### 第一部分：部署数据采集器 (Node Exporter)

> 这是整个监控链路的数据源头。`node_exporter` 是一个轻量级的程序，会采集服务器的CPU、内存、磁盘等硬件和操作系统指标，并等待Prometheus来拉取。建议将它安装在你**需要监控的每一台Linux服务器**上。

1. **下载与安装**
   首先，通过 `wget` 下载最新稳定版的 `node_exporter`（可以从[官方下载页面](https://prometheus.io/download/#node_exporter)获取最新版本号），然后解压并安装

```sh
# 下载 (请用实际最新版本号替换 v1.9.1，或从官网获取)
wget https://github.com/prometheus/node_exporter/releases/download/v1.9.1/node_exporter-1.9.1.linux-amd64.tar.gz
# 解压
tar xvfz node_exporter-1.9.1.linux-amd64.tar.gz
# 将二进制文件移动到系统路径 (推荐)
sudo mv node_exporter-1.9.1.linux-amd64/node_exporter /usr/local/bin/
```

2. **创建服务并启动**
   为了确保 `node_exporter` 能持续稳定运行并在服务器重启后自动启动，推荐使用 `systemd` 将其托管为系统服务

创建服务文件 `/etc/systemd/system/node_exporter.service`，并写入以下内容：

```ini
[Unit]
Description=Prometheus Node Exporter
Wants=network-online.target
After=network-online.target

[Service]
User=nobody
Group=nobody  # 这里需要注意： 在 CentOS/RHEL 系统中，默认的“无特权”组是 nobody，而不是 nogroup（Debian/Ubuntu 系统常用 nogroup ， 生产环境出于安全考虑，不建议以 root 权限运行 node_exporter ， 可以单独配置用户组管理，推荐

Type=simple
ExecStart=/usr/local/bin/node_exporter

[Install]
WantedBy=multi-user.target
```

3. 重新加载 `systemd`，启动并启用服务

```sh

sudo systemctl daemon-reload
sudo systemctl enable --now node_exporter
sudo systemctl status node_exporter # 检查运行状态，应显示 active (running)
```

4. **验证采集器是否工作**
   在服务器本地执行以下命令，如果能返回大量以 `node_` 开头的指标数据，说明采集器已正常运行。

bash

```
curl http://localhost:9100/metrics
```



> **注意**：9100端口是 `node_exporter` 的默认端口，如果服务器有防火墙，需要开放此端口，以便Prometheus能够访问



现在，你需要告诉Prometheus服务器去哪里拉取 `node_exporter` 采集到的数据。

#####  第二部分：部署prometheus 服务

###### 第一步：首先创建用户组

创建 Prometheus 运行所需的专用用户和目录。这是一个重要的安全实践，避免服务拥有过高权限

```sh
# 创建一个无登录权限的系统用户
sudo useradd --no-create-home --system --shell /usr/sbin/nologin prometheus

# 创建配置和数据存储目录
sudo mkdir -p /etc/prometheus
sudo mkdir -p /var/lib/prometheus
```

######  第二步：下载并安装 Prometheus

去[Prometheus 官方下载页面](https://prometheus.io/download/)找到最新稳定版的下载链接，然后用 `wget` 下载

```sh
# 进入临时目录下载 (请将 VERSION 替换为最新版本号，例如 2.53.0)
cd /tmp
wget https://github.com/prometheus/prometheus/releases/download/v2.53.0/prometheus-2.53.0.linux-amd64.tar.gz

# 解压
tar -xzf prometheus-2.53.0.linux-amd64.tar.gz

cd prometheus-2.53.0.linux-amd64/
```

将二进制文件、控制台模板和配置文件复制到正确的位置

```sh
# 复制二进制文件到系统路径
sudo cp prometheus promtool /usr/local/bin/

# 复制控制台模板和库
sudo cp -r consoles console_libraries /etc/prometheus/

# 复制主配置文件
sudo cp prometheus.yml /etc/prometheus/prometheus.yml

# 将整个配置目录的所有权交给 prometheus 用户
sudo chown -R prometheus:prometheus /etc/prometheus /var/lib/prometheus
```

###### 第三步： 配置 Prometheus 为系统服务

这是让 Prometheus 能在后台稳定运行的关键步骤。使用 `systemd` 可以方便地管理它的启动、停止和开机自启

1. **创建服务文件**：使用 `vi` 或 `vim` 创建 `/etc/systemd/system/prometheus.service`。

   bash

   ```
   sudo vi /etc/systemd/system/prometheus.service
   ```

2. **写入以下内容**：

   ```ini
   [Unit]
   Description=Prometheus Time Series Collection and Processing Server
   Wants=network-online.target
   After=network-online.target
   
   [Service]
   User=prometheus
   Group=prometheus
   Type=simple
   ExecStart=/usr/local/bin/prometheus \
       --config.file=/etc/prometheus/prometheus.yml \
       --storage.tsdb.path=/var/lib/prometheus/ \
       --web.console.templates=/etc/prometheus/consoles \
       --web.console.libraries=/etc/prometheus/console_libraries \
       --web.listen-address=:9090
   
   [Install]
   WantedBy=multi-user.target
   ```

   这个文件告诉系统：以 `prometheus` 用户的身份运行，使用 `/etc/prometheus/prometheus.yml` 作为配置文件，数据存储在 `/var/lib/prometheus/`，并监听默认的 `9090` 端口

启动服务

1.  ```sh
    # 重新加载 systemd 配置
    sudo systemctl daemon-reload
    
    # 启动 Prometheus 服务
    sudo systemctl start prometheus
    
    # 设置 Prometheus 开机自启
    sudo systemctl enable prometheus
    
    # 检查服务运行状态，确保显示为 active (running)
    sudo systemctl status prometheus
    ```

   



验证部署结果

**通过浏览器访问**：在浏览器中输入 `http://<你的服务器IP>:9090`。如果能看到 Prometheus 的 Web UI，说明服务已成功运行



### 第二步：配置数据源 (Data Source)

##### 第一部分：配置Prometheus服务器

>  现在，你需要告诉Prometheus服务器去哪里拉取 `node_exporter` 采集到的数据

1. **编辑Prometheus配置文件**
   找到并编辑Prometheus的配置文件 `prometheus.yml`。

   bash

   ```
   sudo vi /etc/prometheus/prometheus.yml
   ```

2. **添加抓取任务**

   在 `scrape_configs` 部分下，添加一个新的 `job_name`，将 `targets` 改为你运行 `node_exporter` 的服务器IP地址和端口9100

   ```yam
   scrape_configs:
     # 抓取 Prometheus 自身的监控指标
     - job_name: "prometheus"
       static_configs:
         - targets: ["192.168.100.101:9090"]
   
     # 抓取 Node Exporter 的监控指标 , 注意 这里必须要加入这个数据源的获取任务
     - job_name: "node_exporter"
       static_configs:
         - targets: ["192.168.100.101:9100"]
   ```

   **安全提示**：`prometheus.yml` 文件对缩进非常敏感，建议使用专业的文本编辑器编辑

   ### 两个 Job 各自的作用

   | Job 名称        | 监控对象                 | 采集的数据示例                                 | 用途                                         |
   | :-------------- | :----------------------- | :--------------------------------------------- | :------------------------------------------- |
   | `prometheus`    | **Prometheus 自身**      | 内存使用量、HTTP请求数、抓取延迟、文件描述符数 | 监控监控系统本身是否健康，告警排查           |
   | `node_exporter` | **Linux 服务器硬件和OS** | CPU、内存、磁盘、网络流量、负载、进程数        | 服务器的资源使用情况，是日常运维最核心的数据 |

   ### 🔍 详细解释

   #### 1️⃣ `job_name: "prometheus"` — 监控 Prometheus 自己

   这是**默认配置**，就像“医生给自己做体检”。它采集 Prometheus 服务自身的运行状态：

   text

   ```
   # 采集的指标示例：
   prometheus_tsdb_head_samples_appended_total    # 已写入的样本数
   prometheus_engine_query_duration_seconds       # 查询耗时
   prometheus_http_requests_total                 # HTTP 请求数
   go_memstats_alloc_bytes                        # 内存使用
   ```

   

   **为什么需要？**

   - 确保 Prometheus 服务本身正常运行
   - 发现性能瓶颈（如抓取超时、存储不足）
   - 用于告警：`prometheus` 挂了，你的监控就全黑了

   ------

   #### 2️⃣ `job_name: "node_exporter"` — 监控 Linux 服务器

   这是你**真正需要的**业务监控数据来源。它采集服务器的硬件和操作系统指标：

   text

   ```
   # 采集的指标示例：
   node_cpu_seconds_total          # CPU 使用时间
   node_memory_MemAvailable_bytes  # 可用内存
   node_filesystem_avail_bytes     # 磁盘剩余空间
   node_network_receive_bytes_total # 网络接收流量
   node_load1                     # 系统负载 1分钟
   ```

   

   **为什么需要？**

   - 查看服务器 CPU 是否跑满（项目性能问题排查）
   - 内存是否泄漏（OOM 风险预警）
   - 磁盘是否快满了（日志清理决策）
   - 网络流量是否异常（被攻击判断）

   

   ### 💡 一句话总结

   > **`prometheus` job 是“监控监控系统的”，`node_exporter` job 是“监控被监控的服务器”的。两者加起来，你才能知道“监控系统是正常的，服务器也是正常的”。**

   

   

   **重启Prometheus**
   配置修改后，需要重启Prometheus服务使配置生效

   ​              sudo systemctl restart prometheus

3. **验证抓取状态**
   在浏览器中打开 `http://<你的Prometheus服务器IP>:9090/targets`，你应该能看到刚刚添加的 `linux-server-monitor` 作业，并且其状态（State）为 **UP**。这表示Prometheus已经成功连接到 `node_exporter` 并开始拉取数据

### 第三部分：在Grafana中添加数据源

1. 登录 Grafana，点击左侧菜单的 **Connections** -> **Data sources**。
2. 点击 **Add data source**，选择 **Prometheus**。
3. 在 **URL** 字段中输入你的 Prometheus 服务地址（例如 `http://localhost:9090`）。
4. **填写关键配置**
   在配置页面，你只需要关注几个核心选项：
   - **Name**：给这个数据源起一个方便识别的名字，例如 `Prometheus-Production`。
   - **Prometheus server URL**：**这是最关键的一步**。请在这里填入你的**Prometheus服务器**的访问地址。例如 `http://localhost:9090`（如果Grafana和Prometheus在同一台机器）或 `http://<你的Prometheus服务器IP>:9090`。
   - 其他选项保持默认即可。
5. 点击底部的 **Save & test**，看到绿色成功提示即表示连接成功。



### 创建监控仪表盘

> Grafana 提供了两种方式来查看系统资源监控：**手动创建面板**和**导入现成模板**。我推荐你先用第二种方式快速看到效果，再学习第一种方式精细调整

### 方式一：导入现成模板

Grafana 官网有大量社区贡献的 Linux 服务器监控模板，最流行的是 Node Exporter 仪表盘（ID: `1860`）

**操作步骤：**

1. **进入导入页面**

   - 点击左侧菜单栏的 **Dashboards**（四个方块图标）
   - 点击 **New** 下拉菜单，选择 **Import**

2. **输入模板 ID**

   - 在 **Import via [grafana.com](https://grafana.com/)** 输入框中输入 `1860`  | **8919 **  | 12633
   - 点击右侧的 **Load** 按钮

3. **配置数据源**

   - 在加载后的页面中，找到 **prometheus** 下拉框
   - 选择你刚才添加的 `prometheus` 数据源
   - 点击 **Import** 按钮

4. **查看仪表盘**

   - 导入成功后会自动跳转到仪表盘页面
   - 你应该能看到类似下图的监控面板，包含 CPU、内存、磁盘、网络等指标：

   如果没有数据，等待 10-15 秒让 Prometheus 先采集一轮数据，然后刷新页面（点击顶部刷新按钮或按 `F5`）。

   

   

### 方式二：通过JSON/代码声明式创建

> 如果你需要高度定制化的仪表盘，可以手动编写 JSON。Grafana 仪表盘的 JSON 结构包含 `title`、`panels`（面板定义）、`variables`（变量定义）等关键字段

对于部署在传统虚拟机上的 Grafana，使用 JSON/代码声明式创建 Linux 监控仪表盘，标准方法是 **Provisioning（配置同步）**。它的核心思想是“配置即代码”，让你可以通过配置文件来管理仪表盘，便于版本控制和自动化部

**准备 JSON 仪表盘文件**

- **获取社区模板**：最快的办法是去 [Grafana 官网仪表盘页面](https://grafana.com/grafana/dashboards/) 找一个 Linux 监控模板，例如经典的“Node Exporter Full”（ID: 1860），然后下载它的 JSON 文件。
- **手动编写**：如果你需要高度定制，也可以自己编写 JSON 文件。下面是一个最简示例，只包含一个显示 CPU 使用率的 panel：

```json
{
  "title": "Linux Server监控",
  "panels": [
    {
      "title": "CPU 使用率",
      "targets": [
        {
          "expr": "100 - (avg by (instance) (rate(node_cpu_seconds_total{mode=\"idle\"}[5m])) * 100)"
        }
      ]
    }
  ],
  "templating": {
    "list": [
      {
        "name": "instance",
        "query": "label_values(node_uname_info, instance)",
        "type": "query"
      }
    ]
  }
}
```

**配置 Provisioning 目录和文件**

- **确定路径**：Grafana 会从特定的 `provisioning` 目录读取配置。默认在 Grafana 的安装目录下（如 Linux 下的 `/etc/grafana/provisioning/`）。你也可以在 Grafana 的主配置文件（`grafana.ini`）中修改路径。
- **创建数据源配置文件（可选）**：这一步**不是必须的**，但如果你想完全自动化，可以在 `provisioning/datasources/` 目录下创建一个 YAML 文件（如 `prometheus.yaml`）来配置 Prometheus 数据源。这样你连在网页上配置数据源这一步都可以省掉。



```yaml
# provisioning/datasources/prometheus.yaml
apiVersion: 1
datasources:
  - name: Prometheus
    type: prometheus
    url: http://localhost:9090
    access: proxy
    isDefault: true
```

1. - **创建仪表盘配置文件**：在 `provisioning/dashboards/` 目录下创建一个 YAML 文件（如 `default.yaml`），告诉 Grafana 去哪里找你的 JSON 仪表盘文件。

   yaml

   ```yaml
   # provisioning/dashboards/default.yaml
   apiVersion: 1
   providers:
     - name: 'Default' # 提供商名称，唯一即可
       orgId: 1
       folder: 'Linux Servers' # 在 Grafana 中创建的文件夹名称
       type: file
       disableDeletion: false
       allowUiUpdates: true # 是否允许在 UI 上修改后覆盖此文件
       options:
         path: /var/lib/grafana/dashboards # 存放 JSON 文件的绝对路径
   ```

   

   - **放置 JSON 文件**：将你准备好的 JSON 仪表盘文件放到上面 `options.path` 指定的目录下，例如 `/var/lib/grafana/dashboards/linux-monitoring.json`。 
     - 需要注意的是，json 中 的 name 必须要和数据源名称一致
     - 所有面板的 `datasource` 字段由 `"${DS_PROMETHEUS}"` 改为 `"prometheus"`。
     - 所有模板变量（`templating.list`）中的 `datasource` 也同步改为 `"prometheus"`。
     - `__inputs` 数组被清空（导入时不再要求映射数据源）。
     - 其余配置（面板、查询、样式、变量定义等）完全保留原样

2. **重启或等待加载**

   - 重启grafana: sudo systemctl restart grafana-server
   - 完成以上配置后，**重启 Grafana 服务**，它会自动加载新的配置和仪表盘。
   - 或者，Grafana 也会在运行期间定期检查该目录的变化（默认每10秒一次），并自动更新仪表盘。

3. **验证**
   登录 Grafana，在仪表盘列表中应该就能看到新导入的 Linux 监控仪表盘了。





![image-20260808152643662](./assets/image-20260808152643662.png)

![image-20260808161907854](./assets/image-20260808161907854-1786177150460-2.png)



# prometheus 告警规则调优

## 一、告警规则设计的核心原则

在企业环境中，告警规则设计需遵循三大原则：

| 原则         | 说明                                                         | 反例                 |
| :----------- | :----------------------------------------------------------- | :------------------- |
| **明确性**   | 告警信息必须包含关键上下文（节点名、当前值、阈值等），让接收者一眼知道问题在哪 | ❌ "CPU过高"          |
| **分级管理** | 通过 `severity` 标签划分 P0/P1/P2 等级别，不同级别对应不同的响应流程 | ❌ 所有告警同等对待   |
| **精简有效** | 目标是尽可能少地发出告警，对**最终用户痛点相关的症状**进行告警，而非捕捉所有可能原因 | ❌ 为每个指标都配告警 |

> 💡 **核心理念**：告警是为了让人**采取行动**。如果一条告警触发后不需要任何人做任何事，它就应该被优化或删除。

## 二、理解告警规则的核心时序概念

在配置之前，必须先理解三个控制告警触发时机的核心概念：

| 概念                      | 说明                                          | 作用                                            |
| :------------------------ | :-------------------------------------------- | :---------------------------------------------- |
| **`for` 持续时间**        | 条件必须**连续满足多长时间**后才触发告警      | 过滤瞬时 spikes，是抵御告警噪音的**最主要手段** |
| **Pending 阶段**          | 条件满足但 `for` 时长未到，告警处于"挂起"状态 | 确认问题是否持续存在                            |
| **`evaluation_interval`** | Prometheus 多久检查一次告警规则               | 决定检测粒度，影响延迟和负载                    |

**状态流转**：`Inactive（未触发）` → `Pending（挂起中）` → `Firing（已触发）`













































































# 在Linux 上构建grafana +loki+alloy 构建企业日志系统 详细步骤

这里有一份在单机 Linux 上使用 **Grafana + Loki + Alloy** 构建企业日志系统的详细步骤指南。

这份指南将指导你完成从安装、配置到最终验证的整个过程。

### 📋 先决条件

在开始前，请确保你的 Linux 服务器满足以下条件：

- **操作系统**：如 Ubuntu 20.04+、Debian 11+ 或 RHEL 9+ / CentOS Stream 9+。
- **权限**：拥有 `sudo` 权限的用户。
- **网络**：能够访问互联网，以下载必要的软件包。
- **硬件**：根据官方建议，至少 **2GB 内存** 和 **20GB 可用磁盘空间**。
- **防火墙**：确保以下端口在内部网络中可访问：
  - `3000`：Grafana Web 界面
  - `3100`：Loki API 服务
  - `12345`：Alloy UI 界面

------

### 🚀 安装指南

这里推荐使用官方软件源进行安装，以便于后续的更新和管理。

#### 1. 安装 Loki 和 Alloy

**对于 Ubuntu/Debian 系统**：

1. 添加 Grafana 的 APT 仓库并安装：

   bash

   ```
   # 下载并安装 GPG 密钥
   wget -q -O - https://apt.grafana.com/gpg.key | sudo gpg --dearmor -o /etc/apt/keyrings/grafana.gpg
   # 添加软件源
   echo "deb [signed-by=/etc/apt/keyrings/grafana.gpg] https://apt.grafana.com stable main" | sudo tee /etc/apt/sources.list.d/grafana.list
   # 更新包列表并安装
   sudo apt-get update
   sudo apt-get install -y loki alloy
   ```

   

   

**对于 RHEL/CentOS 系统**：

1. 添加 Grafana 的 YUM 仓库并安装：

   bash

   ```
   # 导入 GPG 密钥
   wget -q -O gpg.key https://rpm.grafana.com/gpg.key
   sudo rpm --import gpg.key
   # 添加软件源
   sudo tee /etc/yum.repos.d/grafana.repo >/dev/null <<'EOF'
   [grafana]
   name=grafana
   baseurl=https://rpm.grafana.com
   repo_gpgcheck=1
   enabled=1
   gpgcheck=1
   gpgkey=https://rpm.grafana.com/gpg.key
   sslverify=1
   sslcacert=/etc/pki/tls/certs/ca-bundle.crt
   EOF
   # 安装
   sudo dnf install -y loki alloy
   ```

   - 

   - ```
     Alloy: curl http://192.168.100.101:3100/ready
     
     返回 ready  表示成功
     
     
     Loki :  curl http://192.168.100.101:3100/loki/api/v1/labels
     
     
     返回
     {"status":"success","data":["service_name","test"]}
     
     
     ```

   

------

### ⚙️ 配置与启动

#### 1. 配置 Loki

Loki 的默认配置文件通常位于 `/etc/loki/config.yaml`。对于入门，你可以使用默认配置。如果需要自定义，可以编辑此文件。

一个基础配置示例 (`/etc/loki/config.yaml`)：

yaml

```
auth_enabled: false

server:
  http_listen_port: 3100
  grpc_listen_port: 9096
  log_level: debug
  grpc_server_max_concurrent_streams: 1000

common:
  instance_addr: 192.168.100.101
  path_prefix: /tmp/loki
  storage:
    filesystem:
      chunks_directory: /tmp/loki/chunks
      rules_directory: /tmp/loki/rules
  replication_factor: 1
  ring:
    kvstore:
      store: inmemory

query_range:
  results_cache:
    cache:
      embedded_cache:
        enabled: true
        max_size_mb: 100

limits_config:
  metric_aggregation_enabled: true
  enable_multi_variant_queries: true

schema_config:
  configs:
    - from: 2020-10-24
      store: tsdb
      object_store: filesystem
      schema: v13
      index:
        prefix: index_
        period: 24h

pattern_ingester:
  enabled: true
  metric_aggregation:
    loki_address: 192.168.100.101:3100

ruler:
  alertmanager_url: http://192.168.100.101:9093

frontend:
  encoding: protobuf

```



```sh
curl -v -H "Content-Type: application/json" -XPOST \
>   "http://192.168.100.101:3100/loki/api/v1/push" \
>   --data-raw '{"streams": [{"stream": {"hello": "true"}, "values": [["'$(date +%s%N)'", "manual test"]]}]}'


如果在grafana 上能查询到 {test="true"}，则表示alloy 是否正常
```



#### 2. 配置 Alloy 采集日志

Alloy 的配置文件位于 `/etc/alloy/config.alloy`。你需要编辑此文件，定义日志源和目标 Loki。

以下示例配置 Alloy 采集系统的 `/var/log/messages` 和 `/var/log/secure` 日志，并发送到本地 Loki。

1. 编辑配置文件：

   bash

   ```
   sudo vim /etc/alloy/config.alloy
   ```

   

2. 将以下内容粘贴到文件中：

   alloy

   ```
   // 定义日志源
   loki.source.file "system" {
     targets = [
       {__path__ = "/var/log/messages", "job" = "system"},
       {__path__ = "/var/log/secure", "job" = "auth"},
     ]
     forward_to = [loki.write.local.receiver]
   }
   
   // 定义日志写入目标 (Loki)
   loki.write "local" {
     endpoint {
       url = "http://localhost:3100/loki/api/v1/push"
     }
   }
   ```

   

   **注意**：你可以根据需要修改 `targets` 中的 `__path__` 来采集其他日志文件，并添加有意义的 `job` 标签以便在 Grafana 中筛选。

#### 3. 启动所有服务

使用系统服务管理命令依次启动 Loki、Alloy 和 Grafana，并设置为开机自启。

bash

```
sudo systemctl daemon-reload

sudo systemctl enable --now loki
sudo systemctl enable --now alloy
sudo systemctl enable --now grafana-server
sudo systemctl start --now loki
sudo systemctl start --now alloy
sudo systemctl start --now grafana-server

```



#### 4. 开放防火墙端口（可选）

如果防火墙已启用，需要开放相应的端口。

bash

```
# 对于使用 firewalld 的系统 (如 RHEL/CentOS)
sudo firewall-cmd --permanent --add-port=3100/tcp
sudo firewall-cmd --permanent --add-port=3000/tcp
sudo firewall-cmd --reload
```



------

### ✅ 验证服务

执行以下命令，检查各服务是否正常运行。

1. **检查服务状态**：

   bash

   ```
   sudo systemctl status loki alloy grafana-server
   ```

   

2. **验证 Loki 是否就绪**：

   bash

   ```
   curl -s http://192.168.100.101:3100/ready
   ```

   

   如果返回 `ready`，则表示 Loki 已成功启动。

3. **查看 Loki 中的标签**：

   bash

   ```
   curl -G -s "http://192.168.100.101:3100/loki/api/v1/labels"
   ```

   

   这个命令会返回 Loki 中已有的标签列表，可以验证 Alloy 是否成功推送了日志。

------

### 📊 配置 Grafana 数据源

1. 打开浏览器，访问 `http://192.168.100.101:3000`。
2. 使用默认用户名和密码 `admin` 登录，并按要求修改密码。
3. 在左侧菜单栏，点击 **Connections** -> **Add new connection**。
4. 在搜索框中输入 `Loki`，选择 **Loki** 数据源。
5. 点击 **Create a Loki data source** 按钮。
6. 在 **URL** 字段中，输入 Loki 的访问地址 `http://192.168.100.101:3100`。
7. 点击页面底部的 **Save & Test** 按钮。如果看到绿色提示 “Data source is working”，则表示连接成功。

------

### 🔍 后续步骤

完成以上步骤后，你就拥有了一套完整的日志系统。接下来可以：

- **探索日志**：在 Grafana 的 **Explore** 页面，选择 `Loki` 数据源，使用 LogQL 查询语言进行日志查询，例如 `{job="system"}`。
- **构建仪表盘**：根据你的需求创建可视化仪表盘，或导入社区预定义的仪表盘（如 Linux 系统监控仪表盘 ID: `1860`）。
- **配置告警**：在 Grafana 中基于 LogQL 查询配置告警规则，以便在日志中出现异常时及时收到通知。

希望这份指南能帮助你顺利搭建起自己的企业日志系统。



### 修改 Alloy 配置，允许外部访问

如果确认Alloy只监听了 `127.0.0.1`，需要修改其启动参数，让它监听所有网络接口。

1. **编辑Alloy服务配置文件**：

   bash

   ```
   sudo systemctl edit --full alloy
   ```

   

2. **找到启动命令**：
   在文件中找到 `ExecStart` 这一行，它看起来会像这样：

   text

   ```
   ExecStart=/usr/bin/alloy run /etc/alloy/config.alloy
   ```

   

3. **添加监听地址参数**：
   在命令中加上 `--server.http.listen-addr=0.0.0.0:12345`。修改后的行应类似：

   text

   ```
   ExecStart=/usr/bin/alloy run /etc/alloy/config.alloy --server.http.listen-addr=0.0.0.0:12345
   ```

   

4. **保存并退出**，然后重启 Alloy 使配置生效：

   bash

   ```
   sudo systemctl daemon-reload
   sudo systemctl restart alloy
   ```





























































