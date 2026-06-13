import requests


# 采集百度首页
url='https://www.baidu.com/img/flexible/logo/pc/result@2.png'

resp= requests.get(url)

if resp.status_code == 200:
    text= resp.content

    with open("baidu.png",'wb',) as f:
        f.write(text)
















