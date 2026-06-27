# 安装Docker

### 安装前准备：清理旧环境

为了避免冲突，在安装新版本前，建议先移除系统上可能存在的旧版本 Docker 及相关依赖：

```cmd
sudo dnf remove docker \
                docker-client \
                docker-client-latest \
                docker-common \
                docker-latest \
                docker-latest-logrotate \
                docker-logrotate \
                docker-engine \
                podman*
```

### 核心安装步骤

下表汇总了从配置仓库到启动验证的完整流程：

| 步骤               | 操作说明                                                     | 关键命令                                                     |
| :----------------- | :----------------------------------------------------------- | :----------------------------------------------------------- |
| **1. 安装依赖**    | 安装 `yum-utils` 等工具包，并**禁用 CentOS 8 默认的容器模块**（`podman`），以避免冲突。 | bash<br/>sudo dnf install -y yum-utils device-mapper-persistent-data lvm2<br/>sudo dnf module disable container-tools -y<br/> |
| **2. 添加仓库**    | 添加 Docker 官方仓库。为避免网络问题，建议使用**国内镜像源**（如阿里云），速度更快更稳定。 | bash <br/># 推荐使用阿里云镜像源 <br/>sudo yum-config-manager --add-repo https://mirrors.aliyun.com/docker-ce/linux/centos/docker-ce.repo   <br/> |
| **3. 安装 Docker** | 执行安装命令。由于 CentOS 8 已停止维护，强烈建议加上 **`--nobest`** 参数，让系统自动选择兼容性最佳的可用版本，避免因依赖问题导致安装失败。 | bash <br/>sudo yum install -y docker-ce docker-ce-cli containerd.io --nobest <br/> |
| **4. 启动与验证**  | 启动 Docker 服务并设置开机自启，最后运行 `hello-world` 容器来验证安装是否成功。 | bash<br/>sudo systemctl enable --now docker<br/>sudo docker run --rm hello-world<br/> |

```cmd
彻底清除模块化数据
# 1. 1. 准备工作：添加 Docker 仓库，首先，确保你的 Rocky Linux 8 系统已配置 Docker 的官方 YUM 仓库。由于你的系统刚从 CentOS 8 迁移过来，这一步可能已经完成，但检查一下更稳妥
   # 安装仓库管理工具，
sudo dnf install -y yum-utils

# 添加 Docker 官方仓库（Rocky Linux 可直接兼容 CentOS 的仓库[citation:1][citation:10]）

sudo yum-config-manager --add-repo https://mirrors.aliyun.com/docker-ce/linux/centos/docker-ce.repo

sudo yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo


# Rocky Linux 8 的模块化（modularity）元数据出现了混乱
   移除冲突的包
      sudo dnf remove -y container-selinux fuse-overlayfs libslirp slirp4netns
   重置相关的模块流
# 禁用并重置 container-tools 模块
      sudo dnf module reset -y container-tools
      sudo dnf module disable -y container-tools
   清理 DNF 缓存并重建
      sudo dnf clean all
      sudo dnf makecache

# 2.找到确切的版本字符串后,就可以安装你指定的版本了。命令需要包含 docker-ce、docker-ce-cli 和 containerd.io 这三个核心组件
sudo dnf install -y docker-ce-3:20.10.24-3.el8 docker-ce-cli-20.10.24-3.el8 containerd.io

# 或者 开始安装docker
sudo yum install docker-ce-3:20.10.24-3.el8 \
                 docker-ce-cli-1:20.10.24-3.el8 \
                 containerd.io-1.6.28-3.1.el8 \
                 --nobest

# 3. 启动 Docker 并设置开机自启
# 启动并设置开机自启
sudo systemctl start docker
sudo systemctl enable docker

# 核验版本
docker --version

# 配置镜像加速器 : https://github.com/DaoCloud/public-image-mirror
sudo vi /etc/docker/daemon.json
{
  "registry-mirrors": [
    "https://docker.m.daocloud.io"
  ]
}
sudo systemctl daemon-reload
sudo systemctl restart docker
配置生效后，当你执行 docker pull mysql 时，实际的请求流程就变成了：
   docker pull mysql ➔ Docker 尝试连接 registry-1.docker.io ➔ 被 registry-mirrors 拦截 ➔ 自动转向 docker.m.daocloud.io ➔ 从 DaoCloud 镜像站下载

网易云：https://hub-mirror.c.163.com（老牌，比较稳定）。

中科大：https://docker.mirrors.ustc.edu.cn（高校源，速度快但有时限流）


docker info | grep -A 5 "Registry Mirrors"

如果还是失败，那么采用最后方式
docker pull docker.m.daocloud.io/library/redis:latest
```

开启数据包转发，否则无法远程访问处于启动状态的docker容器 
	          vim /usr/lib/sysctl.d/50-default.conf  或者    /etc/sysctl.conf 文件：
	          默认值为0，表示禁止数据包转发，1 表示允许   net.ipv4.ip_forward =1，

之后重启 systemctl restart network 后 ，验证 ： sysctl net.ipv4.ip_forward 

```tsx
net.ipv4.ip_forward = 1
net.ipv6.conf.all.forwarding = 1
```



### 安装docker-compose: 
```cmd
这是 Docker 官方推荐的方式，安装和后续升级都非常方便。

继续执行以下命令安装 Docker Compose 插件

bash
sudo dnf install -y docker-compose-plugin
验证安装结果

bash
docker compose version
如果一切正常，终端会输出类似 Docker Compose version v2.x.x 的信息
```



### 远程管理docker

> 直接暴露Docker的2375端口存在严重风险，因为任何能连接到该端口的人，都能以`root`权限操控你的整个主机。因此，**强烈建议**不要在生产环境或公网中这样操作。下文会介绍相对安全的方法

#### 方案一：为Docker配置安全的TLS连接（推荐）

这是最安全可靠的方式，通过TLS（传输层安全协议）证书对通信进行加密和身份验证。配置完成后，默认端口是**2376**

**第一步：在Linux服务器上生成证书并修改配置**: 在Linux服务器上用OpenSSL生成证书

```cmd
1.1 创建证书存放目录
mkdir -p /etc/docker/certs
cd /etc/docker/certs

1.2 生成 CA（证书颁发机构）私钥和证书
openssl genrsa -aes256 -out ca-key.pem 4096
     1.Enter pass phrase for ca-key.pem:   ← 在这里输入密码（不显示）
     2.Verifying - Enter pass phrase for ca-key.pem:  ← 再次输入确认
     如果你想让后续操作更自动化（不需要每次输入密码），可以去掉 -aes256 参数
# 生成CA证书（有效期10年）
openssl req -new -x509 -days 3650 -key ca-key.pem -sha256 -out ca.pem
     1. 依次按回车即可
     
执行第二条命令时，系统会提示你输入证书信息。其中"Common Name"可以填你的服务器IP或域名，其他字段可选填

1.3 生成服务器私钥和证书签名请求
# 生成服务器私钥
openssl genrsa -out server-key.pem 4096

# 生成证书签名请求（CSR）
openssl req -subj "/CN=192.168.100.101" -sha256 -new -key server-key.pem -out server.csr
   重要：将 <你的服务器IP> 替换为你的实际IP地址。如果使用域名，这里填写域名。

1.4 配置服务器证书的扩展属性
    创建一个extfile文件，指定服务器允许连接的IP地址：
# 将下面的IP替换为你的服务器IP
echo subjectAltName = DNS:<你的域名>,IP:<你的服务器IP>,IP:127.0.0.1 >> extfile.cnf
echo extendedKeyUsage = serverAuth >> extfile.cnf

如果只有IP没有域名，可以省略DNS部分：
echo subjectAltName = IP:<192.168.100.101>,IP:127.0.0.1 >> extfile.cnf


1.5 生成服务器证书 输入密码

openssl x509 -req -days 3650 -sha256 -in server.csr -CA ca.pem -CAkey ca-key.pem -CAcreateserial -out server-cert.pem -extfile extfile.cnf

1.6 生成客户端私钥和证书

# 生成客户端私钥
openssl genrsa -out key.pem 4096

# 生成客户端证书签名请求 （执行执行）
openssl req -subj '/CN=client' -new -key key.pem -out client.csr

# 配置客户端证书扩展属性
echo extendedKeyUsage = clientAuth >> extfile-client.cnf

# 生成客户端证书
openssl x509 -req -days 3650 -sha256 -in client.csr -CA ca.pem -CAkey ca-key.pem -CAcreateserial -out cert.pem -extfile extfile-client.cnf

1.7 设置正确的文件权限并清理临时文件

# 设置正确权限（只有root可读写）
chmod 0400 ca-key.pem server-key.pem key.pem
chmod 0444 ca.pem server-cert.pem cert.pem

# 删除临时文件
rm -f server.csr client.csr extfile.cnf extfile-client.cnf
  此时你应有以下5个文件：ca.pem、ca-key.pem、server-cert.pem、server-key.pem、cert.pem、key.pem
```



这个过程会生成`ca.pem`、`server-cert.pem`、`server-key.pem`几份关键文件。你需要参考官方文档或使用脚本生成证书（注意证书中的IP或域名必须与你的服务器地址匹配）。

之后，编辑Docker的配置文件`/etc/docker/daemon.json`（如果不存在则新建）

```json
{
  "hosts": ["tcp://0.0.0.0:2376", "unix:///var/run/docker.sock"],
  "tlsverify": true,
  "tlscacert": "/etc/docker/ca.pem",
  "tlscert": "/etc/docker/server-cert.pem",
  "tlskey": "/etc/docker/server-key.pem"
}
```

保存后，重启Docker服务

```cmd
 sudo systemctl daemon-reload
 sudo systemctl restart docker
```

#### 第二步：配置Docker守护进程

#### 编辑Docker配置文件

```cmd
2.1 编辑Docker配置文件
sudo nano /etc/docker/daemon.json
输入以下内容（将路径替换为你的证书实际路径）

{
  "hosts": ["unix:///var/run/docker.sock", "tcp://0.0.0.0:2376"],
  "tlsverify": true,
  "tlscacert": "/etc/docker/certs/ca.pem",
  "tlscert": "/etc/docker/certs/server-cert.pem",
  "tlskey": "/etc/docker/certs/server-key.pem"
}

2.2 修改systemd配置（Linux必需）

由于daemon.json中配置了hosts，需要同步修改systemd配置，否则Docker启动会冲突
sudo mkdir -p /etc/systemd/system/docker.service.d
sudo vim /etc/systemd/system/docker.service.d/override.conf

输入以下内容：
[Service]
ExecStart=
ExecStart=/usr/bin/dockerd

2.3 重启Docker服务
sudo systemctl daemon-reload
sudo systemctl restart docker

2.4 验证Docker是否在2376端口监听
sudo netstat -lntp | grep 2376

2.5 配置防火墙放行2376端口
sudo firewall-cmd --zone=public --add-port=2376/tcp --permanent
sudo firewall-cmd --reload
如果你使用的是云服务器（阿里云、腾讯云、AWS等），还需要在云控制台的安全组中放行2376端口（入方向）
```



### 客户端连接配置

````cmd
3.1 将证书复制到客户端
将服务器上的三个证书文件安全地复制到你的客户端电脑：
ca.pem
cert.pem
key.pem

# 在客户端电脑执行（将<用户名>和<服务器IP>替换为实际值） 建议保存在~/.docker/目录下。
scp root@192.168.100.101:/etc/docker/certs/{ca.pem,cert.pem,key.pem} C:/Users/yangkaihu/.docker/



使用 PowerShell 重新执行命令

3.2 测试连接 （客户端执行）
docker --tlsverify \
    --tlscacert=~/.docker/ca.pem \
    --tlscert=~/.docker/cert.pem \
    --tlskey=~/.docker/key.pem \
    -H tcp://192.168.100.101:2376 version
    或者写成一行（更方便）：
    
docker --tlsverify --tlscacert=%USERPROFILE%\.docker\ca.pem --tlscert=%USERPROFILE%\.docker\cert.pem --tlskey=%USERPROFILE%\.docker\key.pem -H tcp://192.168.100.101:2376 version   


3.3 设置环境变量（可选，简化后续操作） 之后直接运行docker ps等命令即可
export DOCKER_HOST=tcp://<服务器IP>:2376
export DOCKER_TLS_VERIFY=1
export DOCKER_CERT_PATH=~/.docker
````



**第二步：配置防火墙，允许2376端口的访问**

需要确保服务器的防火墙允许外部访问2376端口

```cmd
# 如果是iptables
sudo iptables -A INPUT -p tcp --dport 2376 -j ACCEPT
# 如果是firewalld
sudo firewall-cmd --zone=public --add-port=2376/tcp --permanent
sudo firewall-cmd --reload
```

> 如果你用的是阿里云、腾讯云等云服务器，记得还要在云平台的“安全组”规则中放行这个端口

**第三步：从客户端电脑连接**

首先，把第一步生成的`ca.pem`、`cert.pem`、`key.pem`这三个客户端证书文件，从服务器复制到你的本地电脑（例如保存在`~/.docker/`目录下）。

然后，在你的本地终端执行连接命令：

```cmd
docker --tlsverify \
    --tlscacert=/path/to/ca.pem \
    --tlscert=/path/to/cert.pem \
    --tlskey=/path/to/key.pem \
    -H tcp://<你的服务器IP>:2376 version
```

```cmd

如果一切正常，它会打印出服务端和客户端的Docker版本信息。

你可以通过设置环境变量来简化后续操作，免去每次都要输入一长串参数
export DOCKER_HOST=tcp://<你的服务器IP>:2376 DOCKER_TLS_VERIFY=1 DOCKER_CERT_PATH=/path/to/your/certs
```



## 安装替换python3

Rocky Linux 8 默认安装的 Python 版本是 3.6.x 。如果你需要更新的版本（如 3.9、3.11 或更高），可以使用源码编译或第三方仓库，这部分我会在第 4 点中补充

### 方法一：使用 dnf 包管理器安装（最简单，推荐）

这是最推荐的方式，安装和后续维护都最方便。

```cmd
1. 更新系统包索引
打开终端，先更新一下软件源：
sudo dnf update -y

2. 安装 Python 3 ,直接使用 dnf 命令安装：
sudo dnf install python3 -y
3. 验证安装 ,安装完成后，检查一下版本，确认是否成功：
python3 -V
4. 安装 pip（Python 包管理器）
   pip 是用来安装 Python 第三方库的工具。虽然安装 Python 时可能会自动装上，但为了确保万无一失，可以单独运行一下：

sudo dnf install python3-pip -y

如果你想用 python 命令
   方法一：安装 python3 的 alternatives 配置（官方推荐方式）
    sudo alternatives --set python /usr/bin/python3
    
    如果提示 python 未配置过，先运行：
    sudo alternatives --install /usr/bin/python python /usr/bin/python3 1
```

- 下载并解压: wget https://www.python.org/ftp/python/3.6.5/Python-3.6.5.tgz

- 安装编译依赖：  

  dnf -y install zlib-devel bzip2-devel openssl-devel ncurses-devel sqlite-devel readline-devel tk-devel gcc make gdbm-devel db4-devel libpcap-devel xz-devel libffi-devel libffi-devel

- 编译安装:
  
```
    ./configure --prefix=/usr/local/bin/Python-3.6.5
     
     make && make install  
```
-  安装成功,  创建软连接：
   -   ln -s /usr/local/bin/python-3.6.5/bin/python3.6   /usr/bin/python3  ,  
   -  同时 pip3 也是如此  ln -s /usr/local/bin/python-3.6.5/bin/pip3.6   /usr/bin/pip3

此时还是使用python2,  此时需要配置环境变量：

**方法一：使用** `update-alternatives` **(推荐)**

```tsx
# 添加 Python2 到 alternatives (如果未添加):
sudo update-alternatives --install /usr/bin/python python /usr/bin/python2 100

#添加 Python3 到 alternatives: 注意：数字150高于100，意味着python3优先级更高。
sudo update-alternatives --install /usr/bin/python python /usr/bin/python3 150

# 切换默认版本:
执行以下命令，根据提示选择 python3 的编号：
sudo update-alternatives --config python

```

**修改用户别名 (个人推荐，不影响系统)**

```
# 打开配置文件 (Bash用户):
vi ~/.bashrc

#在文件末尾添加：
alias python='/usr/bin/python3'

# 使配置生效：
source ~/.bashrc
```



## 安装MySQL

```cmd
rpm -qa | grep mysql
rpm -qa | grep mariadb
rpm -e --nodeps mariadb-libs   //卸载mariadb
```

1.  下载  [mysqld  ]( https://downloads.mysql.com/archives/community/)   根据最新资料（截至2025年中），**MySQL  8.0.42   LTS** 是当前最为稳定且推荐的版本。

````cmd
拉取 MySQL 镜像
  # 拉取最新版本
docker pull mysql:latest (8.0.42)


设置挂载路径
# 1. 创建目录
mkdir -p /mysql-data/custom/data
mkdir -p /mysql-data/custom/config
mkdir -p /mysql-data/logs

# 2. 设置正确的权限（MySQL 容器内用户 UID 通常是 999）
chown -R 999:999 /mysql-data/custom/data
chown -R 999:999 /mysql-data/custom/config


运行 MySQL 容器

# 启动命令
  docker run -d \
  --name mysql \
  --restart unless-stopped \
  --memory="2g" \
  --cpus="2" \
  -p 3306:3306 \
  -v /mysql-data/data:/var/lib/mysql \
  -v /mysql-data/config:/etc/mysql/conf.d \
  -v /mysql-data/logs:/var/log/mysql \
  -e MYSQL_ROOT_PASSWORD=1234 \
  -e MYSQL_DATABASE=codebit \
  -e MYSQL_USER=user \
  -e MYSQL_PASSWORD=1234 \
  -e TZ=Asia/Shanghai \
  mysql:8.0.42 \
  --bind-address=0.0.0.0 \
  --character-set-server=utf8mb4 \
  --collation-server=utf8mb4_unicode_ci \
  --max_connections=500 \
  --innodb_buffer_pool_size=1G \
  --slow_query_log=1 \
  --slow_query_log_file=/var/log/mysql/slow.log \
  --long_query_time=2


配置远程访问权限

# 进入容器
docker exec -it mysql mysql -uroot -p1234

# 在 MySQL 中执行
ALTER USER 'root'@'%' IDENTIFIED WITH mysql_native_password BY '1234';
GRANT ALL PRIVILEGES ON *.* TO 'root'@'%' WITH GRANT OPTION;
FLUSH PRIVILEGES;
EXIT;
````

## redis 安装

```cmd
拉取：
 docker pull redis:latest
 
 配置文件（生产推荐）
 =====================================================================================
# 创建配置文件
cat > /redis-data/redis.conf <<'EOF'
# 网络配置 - 允许远程连接
bind 0.0.0.0
port 6379
protected-mode no
tcp-backlog 511
timeout 0
tcp-keepalive 300

# 安全配置 - 必须设置密码（远程连接必备）
requirepass yangkaihu@1

# 持久化配置
appendonly yes
appendfsync everysec
appendfilename "appendonly.aof"

# RDB 配置
save 900 1
save 300 10
save 60 10000
stop-writes-on-bgsave-error no
rdbcompression yes
rdbchecksum yes
dbfilename "dump.rdb"

# 内存管理
maxmemory 2gb
maxmemory-policy allkeys-lru

# 日志配置
loglevel notice
logfile ""

# 慢查询日志
slowlog-log-slower-than 10000
slowlog-max-len 128

# 性能优化
databases 16
EOF
======================================================================================
chmod 644 /redis-data/redis.conf
chown -R 999:999 /redis-data
修改完后：重启： docker restart redis
# 启动容器
docker run -d \
  --name redis \
  --restart unless-stopped \
  -p 6379:6379 \
  -v /redis-data:/data \
  -v /redis-data/redis.conf:/usr/local/etc/redis/redis.conf \
  redis:latest \
  redis-server /usr/local/etc/redis/redis.conf
```

```sh
或者脚本模式

#!/bin/bash

# --- 1. 前置系统调优 (需要 root 权限) ---
# 优化内存分配策略，避免 fork 失败 [citation:4][citation:9]
sysctl -w vm.overcommit_memory=1
echo 'vm.overcommit_memory=1' >> /etc/sysctl.conf

# 禁用透明大页，降低延迟 [citation:4][citation:9]
echo never > /sys/kernel/mm/transparent_hugepage/enabled
# 将禁用命令加入 rc.local 保证重启后生效
echo 'echo never > /sys/kernel/mm/transparent_hugepage/enabled' >> /etc/rc.local

# --- 2. 创建必要的目录结构 ---
mkdir -p /redis-data/{data,conf,logs}
chown -R 999:999 /redis-data # Redis 容器内默认使用 uid 999

# --- 3. 生成优化后的配置文件 ---
cat > /redis-data/conf/redis.conf <<EOF
# 网络配置
port 6379
bind 0.0.0.0
tcp-backlog 1024                    # 高并发下提升连接队列长度 [citation:7]
tcp-keepalive 60                    # 检测死连接 [citation:7]

# 安全配置 (生产环境必选)
requirepass your-strong-password-here   # 设置强密码
rename-command CONFIG "CONFIG_CMD"      # 重命名危险命令，防止误操作 [citation:1]
rename-command FLUSHALL "FLUSHALL_CMD"

# 内存管理 (Critical)
maxmemory 4gb                       # 根据服务器实际内存的 3/4 设置 [citation:7][citation:9]
maxmemory-policy allkeys-lru        # 缓存场景推荐策略 [citation:7][citation:9]

# 持久化配置 (混合模式，兼顾性能与数据安全)
save 900 1                          # RDB 快照策略 [citation:7][citation:8]
save 300 10
save 60 10000
rdbcompression yes
dbfilename dump.rdb

appendonly yes                      # 开启 AOF 持久化 [citation:8]
appendfsync everysec                # 每秒同步，最多丢1秒数据 [citation:7][citation:8]
appendfilename "appendonly.aof"
auto-aof-rewrite-percentage 100
auto-aof-rewrite-min-size 64mb
aof-use-rdb-preamble yes            # 开启混合持久化 (Redis 4.0+) [citation:8]

# 慢查询日志
slowlog-log-slower-than 10000       # 记录耗时超过10毫秒的操作 [citation:7]
slowlog-max-len 128

# 其他优化
databases 16
stop-writes-on-bgsave-error no     # 磁盘故障时，允许继续写入，避免服务不可用 [citation:7]
EOF

# --- 4. 运行 Docker 容器 ---
docker run -d \
  --name redis \
  --restart unless-stopped \
  --memory="6g" \
  --cpus="4" \
  -p 6379:6379 \
  -v /redis-data/data:/data \
  -v /redis-data/conf/redis.conf:/usr/local/etc/redis/redis.conf \
  -v /redis-data/logs:/var/log/redis \
  redis:latest \
  redis-server /usr/local/etc/redis/redis.conf

echo "Redis 生产环境容器已启动。
```



## 部署Ollama



1. 下载 go 语言支持 [go 官网下载页面](https://go.dev/dl/)  

2. 解压： sudo tar -C /usr/local -xzf go1.22.5.linux-amd64.tar.gz

3. ```cmd
   export PATH=$PATH:/usr/local/go/bin
   ```

4. go version

或者 使用docker 部署

```cmd
1. 拉取： 
docker pull ollama/ollama

2. 启动容器： 

docker run -d \
  --name ollama \
  -p 11434:11434 \
  -v ollama_data:/root/.ollama \
  -e OLLAMA_HOST=0.0.0.0 \
  --restart unless-stopped \
  ollama/ollama
  
3. 验证是否成功
# 查看容器状态，应该能看到 'ollama' 这个容器是 'Up' 状态
docker ps

# 查看 Ollama 的 API 是否响应，返回空列表说明服务正常[citation:3]
curl http://192.168.100.101:11434/api/tags

拉取并运行一个模型
     Ollama 本身只是个运行平台，它需要具体的模型才能聊天。最火的开源模型之一就是 DeepSeek-R1，你可以根据自己的电脑配置来选择不同“尺寸”的版本

     对于初次尝试，推荐从 1.5b 版本开始，它下载快、占用资源少 ,
     进入 Ollama 容器并拉取模型
# 这里以 1.5b 模型的轻量版为例，体积小，下载快
sh: docker exec -it ollama ollama pull deepseek-r1:1.5b

看到 success 的字样，就说明模型下载完成.和模型聊聊天,下载成功后，可以直接在终端里和它互动，看看效果
docker exec -it ollama ollama run deepseek-r1:1.5b

看到 >>> 符号后，就可以开始打字提问了。想退出对话时，按 Ctrl + D 就行
进阶玩法：给它装个图形界面


给它装个图形界面
# 1. 拉取 Open WebUI 的镜像
docker pull ghcr.io/open-webui/open-webui:main

# 2. 运行 Open WebUI 容器，让它连上刚才启动的 Ollama
docker run -d \
  -p 3000:8080 \
  -v open-webui:/app/backend/data \
  -e OLLAMA_BASE_URL=http://192.168.100.101:11434 \
  --name open-webui \
  --restart always \
  ghcr.io/open-webui/open-webui:main
  
  等 10-15 秒后，执行这个命令确认状态
  docker ps --filter "name=open-webui"
```

1.  配置到Continue 插件



# Git一文带你理解如何使用

* 工作区: 在电脑上能看到的目录
* 版本库: 工作区有一个隐藏目录 .git ， 这个不算工作区，而是git的版本库
* 暂存区: 一般存放在 .git 目录下的index 文件 (.git/index) 中，暂存区有时也叫索引

![](https://i-blog.csdnimg.cn/direct/ef78d80ebe9d4d5ca31eadec6a921cd9.png)

## 基本操作(重点基础操作)
![](https://i-blog.csdnimg.cn/direct/74be59aa5d4946ec87ccc4f5de6c031d.png)

## Git基础知识点

### 常用git 指令

1. 【删除分支】Git删除远程分支： git branch -d 【local_branch_name】|  git push origin –delete 【origin_branch_name】

2. 【查看分支】查看所有的本地和远程分支:  git branch -a

3. 【创建分支】创建本地分支： git branch [Local_branch_name]

4. 【将本地分支v1合并到本地分支v2】

   ```txt
   # 第一步：确保v1 包含最新代码
   # 在合并前，建议先把远程 v1.0.0（或你之前关联的远程分支）的最新代码同步到本地的 v1 中，确保你合并的是最新内容。
   
   # 切到 v1 拉取最新
   git checkout v1
   git pull origin v1.0.0   # 如果跟踪已设置，直接 git pull 即可
   
   # 切回 v2（此时 v2 还是你新建时的旧状态）
   git checkout v2
   
   # 第 2 步：将本地 v1 合并到当前分支 v2, 因为你现在就在 v2 上，直接执行：
   git merge v1
   
   #第 3 步：处理可能的结果
   *若无冲突：合并成功，v2 现在拥有了 v1 的全部代码。此时你可以直接在 v2 上开始开发新功能了。
   
   *若有冲突：Git 会提示哪些文件冲突。用编辑器解决冲突后，执行：
   git add .
   git commit -m "merge v1 into v2"
   ```

   ### 特别提醒（针对“新建 v2”的情况）

   既然你是**新建**的 `v2` 分支，说明它刚创建时是基于某个基点的。执行 `git merge v1` 后：

   - 如果 `v2` 上还没有任何你写的**新提交**，那么这次合并属于**快进合并**（Fast-forward），Git 只会让 `v2` 的指针直接指向 `v1` 的位置。效果上等同于 `v2` 和 `v1` 代码完全一致，非常适合作为开发起点。
   - 如果后续你在 `v2` 上写了很多新代码，而 `v1` 也在不断更新，你只需要**重复执行 `git checkout v2` 和 `git merge v1`**，就能持续把 `v1` 的更新拉进你的开发分支，避免最后集成时出现大规模冲突

   ### 另一种方式（不切换分支）

   如果你不想来回切换分支，也可以直接在当前 `v2` 下执行：

   ```shell
   git fetch origin              # 先拉取远程所有更新
   git merge origin/v1.0.0      # 直接将远程 v1.0.0 合并到当前 v2
   ```

   （前提是远程 `v1.0.0` 的内容就是你想合并的代码，不需要经过本地 `v1` 中转）

5. 【合并 远程分支到本地当前分支上】

   ```txt
   # 先拉取远程最新代码（只更新本地缓存，不会合并到你的工作区）
   git fetch origin  [版本 or tag]
   
   # 然后再合并最新的远程 v1.0.0 到当前分支
   git merge origin/v1.0.0
   ```

   | 命令                      | 合并的内容                                           | 适用场景                                                     |
   | :------------------------ | :--------------------------------------------------- | :----------------------------------------------------------- |
   | `git merge v1`            | 合并**本地 `v1` 分支**上的所有提交                   | 如果你在本地 `v1` 上做过额外修改（未推送到远程），就用这个。 |
   | `git merge origin/v1.0.0` | 合并**远程仓库 `origin` 的 `v1.0.0` 分支**的最新快照 | 如果你本地 `v1` 只是纯粹跟踪远程，且没有本地独有提交，用这个效果一样，且更直接。 |

6. 







### 查看分支树结构

查看分支树结构：git log –graph  ,  也可以给他设置别名，一劳永逸：

-  git config --global alias.tree-full "log --graph --all --pretty=format:'%h %ad %s (%an) %d' --date=short"
-  or  git log --graph --pretty=format:'%C(yellow)%h%Creset %s %Cgreen(%cr)%Creset %C(blue)<%an>%Creset %C(red)%d%Creset' --all
- 或   git config --global alias.tree "log --graph --all --oneline --decorate"

**一句话总结规律：**

**显示顺序优先级：`HEAD`（当前分支） > 本地分支 > 远程分支 > 标签**

- 如果 `HEAD` 指向某个分支，那个分支**排第一**。
- 如果没有 `HEAD`（比如是一个不带分支的标签或裸提交），则按**字母顺序**列出本地分支。
- 之后列出远程跟踪分支（通常 `origin/xxx` 按字母顺序）。

**用你的例子验证：**

- **提交 1**：`HEAD` 在 `newFile` → 所以 `HEAD -> newFile` 排第一 → 然后列出同指向该提交的 `origin/1.0.0`。 这里表示 三个引用都指向了同一个提交，所以是并列关系
- **提交 2**：`HEAD` 不在这里（因为 `HEAD` 在 `newFile` 分支上，而该分支已离开 `main`）→ 所以没有 `HEAD` → 按字母顺序列出：`origin/main`（o 前）→ `main`（m 后）

### 推送分支流程

```cmd
git checkout -b 新分支名    # 创建并切换
git add .                  # 添加 到暂存区
git commit -m "说明"        # 提交 本地仓库
git push -u origin 本地分支名:新分支名 or 本地支名（默认推送到远程仓库的当前分支） # 推送并创建远程分支
```

| 写法                     | 效果                         |
| :----------------------- | :--------------------------- |
| `git push origin A`      | 本地 `A` 推送到远程 `A`      |
| `git push origin A:B`    | 本地 `A` 推送到远程 `B`      |
| `git push -u origin A:B` | 推送 + 本地 `A` 追踪远程 `B` |

**简单记忆**：`本地分支:远程分支`，冒号左边是你本地的名字，右边是远程的名字

### 分支切换与隐藏

当前分支有**未提交的修改**，而 `git checkout` 切换到其他分支时，这些修改会被覆盖，所以 Git 阻止了你

1. 临时保存

      -  暂存当前所有修改： git stash , 
      -  恢复最近一次暂存并删除记录  ：  git stash pop  stash@{0}
      -  恢复最近一次暂存（保留记录）:   git stash apply  stash@{0}

2.  如果想把修改的带到新分支：

      -  使用 stash 再 apply

        - ```cmd
          git stash
          git checkout newFile
          git stash pop
          ```


### 合并分支

```g
$ git tree
* commit 066d1511f8bfb913b40a204a60ca26427f4c0a38 (HEAD -> v1.0.0, origin/1.0.2)
| Author: yangkaihu <yangkaihu@yeah.net>
| Date:   Sat May 23 11:03:52 2026 +0800
|
|     modify React.cmd
|
* commit cc4cd2d824d3f9aba3d17f1701b3833b3d87c3a7 (1.0.2)
| Author: yangkaihu <yangkaihu@yeah.net>
| Date:   Sat May 16 14:19:14 2026 +0800
|
|     提交笔记
|
* commit 8c6034df581693f24b0260b3b6803b8cfff7e2df (origin/1.0.1)
| Author: yangkaihu <yangkaihu@yeah.net>
| Date:   Tue May 12 19:25:47 2026 +0800
|
|     最终提交
|
* commit cc70d3ad1b2d9b32ff9e2b9fb1a782aebf25d3a4
| Author: yangkaihu <yangkaihu@yeah.net>
| Date:   Sun May 10 17:14:22 2026 +0800
|
|     更新了镜像地址
|
* commit 1ca8b62aaa9cc21496dd98975ef3e4c40d2ec02b
| Author: yangkaihu <yangkaihu@yeah.net>
| Date:   Sat May 9 20:02:39 2026 +0800
|
|     chmod tab
|
* commit 629981b4f8a3e03a8f983e7f8657568be09104c5
| Author: yangkaihu <yangkaihu@yeah.net>
| Date:   Sat May 9 19:50:40 2026 +0800
|
|     修改了React 文件内容中的相关信息
|
* commit 8a9c1808db9f7633cca4ed4f4afad7c17ae60848
| Author: yangkaihu <yangkaihu@yeah.net>
| Date:   Sat May 9 19:08:02 2026 +0800
|
|     提交记录
|
* commit dc22bdb1d81de4c926fc6065b4be90404bf74e82
| Author: netCode-x <yangkaihu@yeah.net>
| Date:   Tue May 5 13:30:19 2026 +0800
|
|     Update React笔记.md
|
* commit 1d16585ec13f5dad9f41a8bab8ea6aa00585b561
| Author: yangkaihu <yangkaihu@yeah.net>
| Date:   Tue May 5 11:27:07 2026 +0800
|
|     react 笔记做了一些内容上的修改和增加
|
* commit e9cc8608a6ca0b7235a9686f6c9e8171409d67cb (origin/1.0.0, newFile)
| Author: yangkaihu <yangkaihu@yeah.net>
| Date:   Mon May 4 18:10:56 2026 +0800
|
|     对笔记做了浓缩
|
* commit 4ce3c57cf512dc7217ff44e1eb9f3d854bd80c73 (origin/main, origin/HEAD, main)
  Author: yangkaihu <yangkaihu@yeah.net>
  Date:   Sun May 3 09:03:40 2026 +0800

      First commit
(END)
| Author: netCode-x <yangkaihu@yeah.net>
| Date:   Tue May 5 13:30:19 2026 +0800
|
|     Update React笔记.md
|
* commit 1d16585ec13f5dad9f41a8bab8ea6aa00585b561
| Author: yangkaihu <yangkaihu@yeah.net>
| Date:   Tue May 5 11:27:07 2026 +0800
|
|     react 笔记做了一些内容上的修改和增加
|
* commit e9cc8608a6ca0b7235a9686f6c9e8171409d67cb (origin/1.0.0, newFile)
| Author: yangkaihu <yangkaihu@yeah.net>
| Date:   Mon May 4 18:10:56 2026 +0800
|
|     对笔记做了浓缩
|
* commit 4ce3c57cf512dc7217ff44e1eb9f3d854bd80c73 (origin/main, origin/HEAD, main)
  Author: yangkaihu <yangkaihu@yeah.net>
  Date:   Sun May 3 09:03:40 2026 +0800

      First commit

======================================================================================
```

根据你提供的 Git 历史，当前状态如下：

- **当前分支**：`v1.0.0`（HEAD 指向 `066d151`）
- **`main` 分支**：指向 `4ce3c57`（最早的那个 `First commit`）
- **`v1.0.0` 与 `main` 的差异**：`v1.0.0` 包含从 `e9cc860` 到 `066d151` 的所有提交，而 `main` 只有一个初始提交，因此你的 `v1.0.0` 分支有大量 `main` 没有的内容。

#### 目标一: 将本地分支修改合并到 main

##### 方法 1：直接合并（推荐，保留完整历史）

> 假设当前所在分支是v1.0.0 , 那么，建议先将v1.0.0 合并到本地main 分支上，让后在推送到远程分支main

```# 1. 确保当前在 v1.0.0 分支（你已经在了）
# 1. 切换到 v1.0.0 并拉取远程最新
git checkout v1.0.0
git pull origin v1.0.0          # 或 git merge origin/v1.0.0

# 2. 切换到 main 并更新到最新
git checkout main
git pull origin main

# 3. 合并 v1.0.0 到 main
git merge v1.0.0

# 4. 解决冲突（若有），然后提交
# git status
# 编辑冲突文件 → git add <file> → git commit

# 5. 推送合并后的 main
git push origin main
```



如果希望合并后 `main` 的提交历史保持整洁（单线），也可以使用 `rebase` 后再合并，但你的分支历史比较复杂，建议直接用 `merge`。

##### 方法 2：变基后再合并（使历史更线性）

```bash
git checkout v1.0.0
git rebase main          # 将 v1.0.0 的提交移动到 main 的最新提交之后
git checkout main
git merge v1.0.0         # 此时是 fast-forward 合并
git push origin main
```

如果你的 `v1.0.0` 已经推送到远程并被别人基于它开发过，不要用 rebase，否则会改写历史。从你的输出看，`origin/1.0.2` 指向了最新的 `066d151`，但 `origin/1.0.0` 还在旧提交。如果你不确定是否多人协作，直接用 `merge` 最安全

#### 目标二：同步各个分支

从你的输出看，有几个分支的状态不一致：

| 本地分支  | 指向的提交                                                   | 远程跟踪分支                  | 是否同步   |
| :-------- | :----------------------------------------------------------- | :---------------------------- | :--------- |
| `v1.0.0`  | `066d151` (最新)                                             | 无直接远程对应                | 需推送     |
| `1.0.2`   | `cc4cd2d` (比最新落后1个提交)                                | `origin/1.0.2` 指向 `066d151` | 落后于远程 |
| `1.0.1`   | 不存在于本地？根据图，本地没有 `1.0.1` 分支，只有 `origin/1.0.1` | `origin/1.0.1` 指向 `8c6034d` | -          |
| `newFile` | `e9cc860`                                                    | 无远程对应                    | 落后很多   |
| `main`    | `4ce3c57`                                                    | `origin/main` 相同            | 已同步     |

#### 同步步骤建议：

##### 1. 将本地 `1.0.2` 与远程 `origin/1.0.2` 同步（因为远程已经更新到 `066d151`）

bash

```
git checkout 1.0.2
git reset --hard origin/1.0.2   # 使本地 1.0.2 完全等于远程 1.0.2
# 或者使用 git pull --rebase
```



> ⚠️ 如果本地 `1.0.2` 有未推送的修改，请先备份或使用 `git merge` 而不是 `reset --hard`。

##### 2. 推送本地 `v1.0.0` 到远程，并让它跟踪 `origin/v1.0.0`（如果远程没有这个分支）

bash

```
git checkout v1.0.0
git push -u origin v1.0.0      # 创建远程分支 v1.0.0 并建立跟踪
```



##### 3. 删除或忽略过时的 `newFile` 分支（如果需要）

bash

```
git branch -d newFile          # 如果不再需要
# 或 git branch -D newFile 强制删除
```



##### 4. 将 `origin/1.0.0` 也更新到最新（如果希望它指向最新提交）

当前 `origin/1.0.0` 指向 `e9cc860`，而 `v1.0.0` 已经领先很多。如果你希望远程的 `1.0.0` 分支也代表最新内容：

bash

```
git push origin v1.0.0:1.0.0   # 将本地 v1.0.0 推送到远程的 1.0.0 分支
```



##### 5. 删除本地的 `1.0.1` 分支（如果没有本地修改）

bash

```
git branch -d 1.0.1            # 如果本地存在
# 或者直接删除远程跟踪引用（不影响远程分支本身）
git branch -dr origin/1.0.1
```



------

##### 总结命令序列（直接复制执行）

假设你希望：

- 将 `v1.0.0` 合并到 `main`
- 同步 `1.0.2` 使其等于远程 `origin/1.0.2`
- 推送 `v1.0.0` 到远程
- 清理过时分支

bash

```
# 1. 同步本地 1.0.2
git checkout 1.0.2
git reset --hard origin/1.0.2

# 2. 合并 v1.0.0 到 main
git checkout main
git merge v1.0.0
git push origin main

# 3. 推送 v1.0.0 到远程
git checkout v1.0.0
git push -u origin v1.0.0

# 4. (可选) 更新远程 1.0.0 指向最新内容
git push origin v1.0.0:1.0.0

# 5. 删除本地 newFile 分支
git branch -d newFile

# 6. 删除本地对 1.0.1 的远程跟踪引用（如果存在）
git branch -dr origin/1.0.1
```



执行前建议先用 `git status` 确认工作区干净。如果合并时遇到冲突，按提示解决后 `git add . && git commit`。

如果你的实际意图只是“同步所有分支使它们都指向最新的 `066d151`”，那么更简单：用 `git push origin v1.0.0:1.0.0`、`git push origin v1.0.0:main` 等强制推送（需要 `-f` 参数），但这会丢失 `main` 上的 `First commit` 历史（除非你明确要覆盖）。通常不建议覆盖 `main`，而是合并过去。





## 如何优雅的整合远程项目到本地上

1. **想让历史干净、线性，选 `rebase`**
   -  拉取远程特定分支到本地仓库： git  fetch origin  1.0.1  ,  修改之后先 add 再 提交 本地仓库
     - 选择变基： git rebase origin/v1.0.1
       -  推送远程仓库： git push origin HEAD:v1.0.1
     - 选择合并： git  merge origin/v1.0.1
       -   推送远程仓库： git push origin HEAD:v1.0.1



# Linux  

## Linux 安装 RockyLinux

1.  下载： [VM](https://www.sysgeek.cn/install-vmware-workstation-pro/#0-下载-vmware-workstation-pro-个人免费版) 和 镜像 [centos8](https://wiki.centos.org/Download.html)    [almalinux](https://almalinux.org/get-almalinux/)   或者 安装   [RockeyLinux](https://rockylinux.org/download)

```markdown
最新密匙
    4A4RR-813DK-M81A9-4U35H-06KND    NZ4RR-FTK5H-H81C1-Q30QH-1V2LA     
    JU090-6039P-08409-8J0QH-2YR7F    4Y09U-AJK97-089Z0-A3054-83KLA 
    4C21U-2KK9Q-M8130-4V2QH-CF810   MC60H-DWHD5-H80U9-6V85M-8280D
通用密钥
    JU090-6039P-08409-8J0QH-2YR7F
```

2. 网络配置
   1. 手动配置网络：修改： /etc/sysconfig/network-script/ifcfg-ens33

```mariadb
IPADDR=192.168.1.11 #网卡IP地址
NETMASK=255.255.255.0 #子网掩码
GATEWAY=192.168.1.2 #网卡网关地址
DNS1=8.8.8.8 #网卡DNS地址

重启使其生效。使用命令：service network restart / systemctl restart network
```



##  CentOS 8 迁移到 Rocky Linux 8

#### 迁移步骤详解

下表汇总了从 CentOS 8 迁移到 Rocky Linux 8 的核心步骤和命令，你可以对照执行。

| 步骤                          | 操作说明                                                     | 关键命令                                                     |
| :---------------------------- | :----------------------------------------------------------- | :----------------------------------------------------------- |
| **1. 备份系统 (极其重要)**    | 迁移操作存在风险，务必通过备份系统或快照等方式，备份所有重要数据和应用配置。 | 参考说明，使用系统快照、`dd` 或 `tar` 等工具进行备份。       |
| **2. 更新当前 CentOS 8 系统** | 将现有的 CentOS 8 系统更新到最新状态，以减少潜在的包冲突。   | bash   <br/>sudo dnf update -y   <br/>sudo reboot   <br/>    |
| **3. 下载并准备迁移脚本**     | 下载 Rocky Linux 官方提供的 `migrate2rocky.sh` 脚本，并为其添加可执行权限。 | bash           <br/># 下载脚本  <br/>curl https://github.com/rocky-linux/rocky-tools/blob/main/migrate2rocky/migrate2rocky.sh -o migrate2rocky.sh    <br/># 添加执行权限  （Centos-base.repo 要 原来的）        <br/>chmod +x migrate2rocky.sh      <br/> |
| **4. 执行迁移**               | 运行脚本，并添加 `-r` 参数。脚本会自动将 CentOS 的仓库和软件包替换为 Rocky Linux 的版本。 | `bash<br/>sudo ./migrate2rocky.sh -r<br/>                    |
| **5. 重启系统**               | 脚本执行完毕并显示 "Complete!" 后，重启系统以加载新的内核和配置。 | `bash<br/>sudo reboot<br/>`                                  |
| **6. 验证迁移结果**           | 重启后，登录系统并检查 OS 版本和内核，确认已成功迁移至 Rocky Linux。 | bash      <br/> cat /etc/redhat-release    <br/>hostnamectl     <br/>uname -r     <br/> |

####  重要注意事项

在开始迁移前，有几个关键点需要你特别留意：

- **备份是重中之重**：虽然 `migrate2rocky` 脚本在大多数情况下能稳定工作，但任何系统级操作都存在风险。**请务必在操作前完成整个系统或关键数据的完整备份**。
- **在生产环境谨慎操作**：如果你的 CentOS 8 是生产服务器，强烈建议**先在预生产环境或测试机上进行演练**，确认所有应用和服务兼容后再对生产环境进行操作。
- **处理第三方软件**：迁移后，系统核心库可能会升级。对于自己编译或第三方提供的非标准软件（如通过源码安装或特定 `.tar.gz` 包分发的），迁移后务必进行充分的功能测试，确保其在新系统上运行正常。

#### 恢复 CentOS 8 原始仓库配置

```cmd
# 1. 备份当前仓库配置
sudo mkdir -p /root/yum-backup
sudo cp -r /etc/yum.repos.d/* /root/yum-backup/

# 2. 删除所有现有仓库文件
sudo rm -f /etc/yum.repos.d/*

# 3. 彻底清理并替换仓库文件（最后手段），方案二因为网络或依赖问题也失败了，我们可以尝试手动替换文件，但请注意，这有一定风险，强烈建议做好系统快照或备份

将备份的恢复

# 4. 清理缓存
sudo dnf clean all
sudo dnf makecache

# 安装 yum-utils（脚本需要这个工具）
sudo dnf install -y yum-utils
```

3. 更新Rocky centOs 8   的  yum 源
   1. 下载 [wget](https://mirrors.aliyun.com/centos/7.9.2009/os/x86_64/Packages/) 并安装rpm -ivh  xxx.rpm  

```cmd
重建 Rocky Linux 8 官方源配置文件，请按顺序执行以下命令。我会直接使用阿里云的镜像地址，一步到位。

第1步：创建 BaseOS 仓库文件
cat > /etc/yum.repos.d/Rocky-BaseOS.repo << 'EOF'
[baseos]
name=Rocky Linux $releasever - BaseOS
baseurl=https://mirrors.aliyun.com/rockylinux/$releasever/BaseOS/$basearch/os/
gpgcheck=1
enabled=1
gpgkey=https://mirrors.aliyun.com/rockylinux/RPM-GPG-KEY-Rocky-8
EOF
第2步：创建 AppStream 仓库文件
cat > /etc/yum.repos.d/Rocky-AppStream.repo << 'EOF'
[appstream]
name=Rocky Linux $releasever - AppStream
baseurl=https://mirrors.aliyun.com/rockylinux/$releasever/AppStream/$basearch/os/
gpgcheck=1
enabled=1
gpgkey=https://mirrors.aliyun.com/rockylinux/RPM-GPG-KEY-Rocky-8
EOF
第3步：创建 Extras 仓库文件
cat > /etc/yum.repos.d/Rocky-Extras.repo << 'EOF'
[extras]
name=Rocky Linux $releasever - Extras
baseurl=https://mirrors.aliyun.com/rockylinux/$releasever/extras/$basearch/os/
gpgcheck=1
enabled=1
gpgkey=https://mirrors.aliyun.com/rockylinux/RPM-GPG-KEY-Rocky-8
EOF
第4步：创建 PowerTools 仓库文件（可选，但很多依赖需要它）

cat > /etc/yum.repos.d/Rocky-PowerTools.repo << 'EOF'
[powertools]
name=Rocky Linux $releasever - PowerTools
baseurl=https://mirrors.aliyun.com/rockylinux/$releasever/PowerTools/$basearch/os/
gpgcheck=1
enabled=1
gpgkey=https://mirrors.aliyun.com/rockylinux/RPM-GPG-KEY-Rocky-8
EOF

第5步：清理并禁用旧的 CentOS 源

# 清理所有旧的缓存
sudo dnf clean all

# 把之前残留的 CentOS 源文件移走（如果存在的话）
sudo mv /etc/yum.repos.d/CentOS-*.repo /etc/yum.repos.d/backup/ 2>/dev/null

# 删除之前那个有问题的 aliyun-rocky.repo（如果还在）
sudo rm -f /etc/yum.repos.d/aliyun-rocky.repo

第6步：重建缓存并验证
# 重新建立元数据缓存
sudo dnf makecache

# 查看现在启用的仓库
dnf repolist

预期结果
现在你应该看到类似这样的输出：

repo id                 repo name
appstream               Rocky Linux 8 - AppStream
baseos                  Rocky Linux 8 - BaseOS
extras                  Rocky Linux 8 - Extras
powertools              Rocky Linux 8 - PowerTools
所有 repo name 都应该以 Rocky Linux 8 开头，不再有任何 CentOS 字样。

最后建议
验证成功后，建议执行一次完整的系统更新，以确保所有软件包都与新的 Rocky Linux 8.10 仓库完全同步：
sudo dnf -y update
更新完成后，建议重启系统：
sudo reboot
```

1.  Linux 系统 必须安装：dnf -y install glibc.i686

2.  **配置SELinux**（**为Linux系统提供精细的权限控制，打破了传统 root 用户无所不能的局面**）：  `/etc/selinux/config` 文件，将 `SELINUX=enforcing` 改为 `SELINUX=disabled` 

3.  Linux 上安装找不到无用包解决方案： dnf -y install epel-release

    


## 防火墙

> Linux防火墙类型主要有iptables和firewalld两种
>
> - iptables是一种静态防火墙，早期在Linux系统中广泛使用，其配置文件位于/etc/sysconfig/iptables中。
> - 而firewalld则是一种动态防火墙，目前已经取代了iptables，配置文件位于/usr/lib/firewalld和/etc/firewalld中

1. systemctl start  /disable/enable /status  firewalld
2. 命令刷新虚拟防火墙:   firewall-cmd --reload 
3. 查看当前防火墙规则：   firewall-cmd --list-all 、查看已经开发的端口   Firewall-cmd --list-ports 
5.  配置端口的入站连接：firewall-cmd --zone=public  --add/--remove-port=<端口号>/tcp  --permanent
6. 允许特定IP地址范围的入站连接

```tsx
firewall-cmd --zone=public --add-source=<IP地址/子网掩码> --permanent
   - 列如：允许来自192.168.0.0/24 子网的连接
         firewall-cmd --zone=public --add-source=192.168.0.0/24 --permanent

查看本机已经开启的端口号
    - centos7以下使用: netstat -ant,7使用ss ：ss -ant
              
Firewalld 端口转发
        firewall-cmd --query-masquerade # 检查是否允许伪装IP
        firewall-cmd --add-masquerade # 允许防火墙伪装IP
        firewall-cmd --remove-masquerade# 禁止防火墙伪装IP
            man firewall-cmd                               ##查看帮助
        
    # 将80端口的流量转发至8080
    firewall-cmd --add-forward-port=port=80:proto=tcp:toport=8080
    
    # 将80端口的流量转发至192.168.0.1的8080端口
    firewall-cmd --add-forward-port=port=80:proto=tcp:toaddr=192.168.0.1:toport=8080
软连接
   ln -s  目标指令1   目标指令2
        给nginx 建立一个可以全局访问的软连接
     ln -s  /usr/local/nginx/sbin/nginx   /usr/local/bin/nginx
    
配置jdk 环境变量：
    export JAVA_HOME=/opt/jdk1.8
    export PATH=$JAVA_HOME/bin:$PATH
// export CLASSPATH=.:$JAVA_HOME/lib/dt.jar:$JAVA_HOME/lib/tools.jar             
```



### 修复 EPEL 仓库

```
# 备份原有配置
sudo cp /etc/yum.repos.d/epel.repo /etc/yum.repos.d/epel.repo.bak

# 编辑 epel 仓库配置
sudo sed -i 's/metalink=/#metalink=/g' /etc/yum.repos.d/epel.repo
sudo sed -i 's/#baseurl=/baseurl=/g' /etc/yum.repos.d/epel.repo
sudo sed -i 's/download.example/pub/' /etc/yum.repos.d/epel.repo
```

```cmd


# 或者直接替换为阿里云的 EPEL Vault 源
sudo cat > /etc/yum.repos.d/epel.repo << 'EOF'
[epel]
name=Extra Packages for Enterprise Linux $releasever - $basearch
baseurl=https://mirrors.aliyun.com/epel-archive/8/Everything/$basearch/
enabled=1
gpgcheck=0
EOF

# 清理缓存
sudo dnf clean all
sudo dnf makecache
```

5.  处理Linux上时间不同步问题
   1. 修改vi /etc/ntp.conf 配置文件

```markdown
Chrony 是 CentOS 8 默认的时间同步工具，性能比 ntp 更好，尤其是在虚拟机环境中。你的系统很可能已经预装了它，可以直接使用：
# 1. 检查是否已安装
rpm -qa | grep chrony

# 2. 如果没有，安装 chrony
sudo dnf install -y chrony

# 3. 启动并设置开机自启
sudo systemctl enable --now chronyd

# 4. 检查同步状态
chronyc sources -v
```

## 环境开发配置

1. 接着进行一个个删除包，输入：rpm -e --nodeps +包名
2. 最后再次：rpm -qa | grep java检查是否删除完即可去[oraclejdk](https://www.oracle.com/java/technologies/downloads/#java8) 官网下载  
3. 配置环境变量： 用vim /etc/profile进入编辑状态，加入下边这段配置
4. 重新加载配置，输入：source /etc/profile

```markdown
export JAVA_HOME=/opt/devtools/jdk1.8.0_341

export PATH=$JAVA_HOME/bin:$PATH
export CLASSPATH=.:$JAVA_HOME/lib/dt.jar:$JAVA_HOME/lib/tools.jar
```

或者 直接下载： yum install -y java-21-openjdk-devel

## linux有两台主机 之间免密配置

1. ssh-keygen -t rsa -P '' -f ~/.ssh/id_rsa  or   

2. ```cmd
   ssh-keygen -t rsa -P ''
   # -t rsa 指定算法，-P '' 表示空密码 ,该命令会在 ~/.ssh/ 目录下生成 id_rsa (私钥) 和 id_rsa.pub (公钥)。
   ```
   
3. 将公钥拷贝到主机B

   ```cmd
   ssh-copy-id -i ~/.ssh/id_rsa.pub user@192.168.1.20
   # 请将 user 替换为HostB的实际用户名
   ```
   




## Linux 路由器

```java
检查服务器基础网络配置
# 查看默认网关（关键！）
     ip route show default
# 正常应显示：default via 192.168.100.2 dev eth0

# 若无网关，临时添加（替换 192.168.100.1 为实际路由器 IP）
     sudo ip route add default via 192.168.100.1

# 检查 DNS（虽测试 IP 可跳过，但后续需用）
     cat /etc/resolv.conf
    
测试内网连通性
    ping -c 3 192.168.100.1      # 能否通路由器？
    ping -c 3 114.114.114.114    # 能否通公网 DNS？（绕过目标 IP 限制）
    ❌ 若 192.168.100.1 不通 → 检查网线/网卡/交换机
    ❌ 若 114.114.114.114 不通但网关通 → 问题在路由器或外网
```

端口转发

1. VMware NAT 端口映射 (适用于宿主机有公网IP)

1. **打开设置**：在 VMware Workstation 中，点击“编辑” -> “虚拟网络编辑器”。
2. **选择NAT模式**：选中 VMnet8 (NAT模式)，点击“NAT设置”。
3. **添加映射**：点击“添加”，配置端口转发规则：
   - **主机端口**：外网访问的端口（如 `8080`）。
   - **虚拟机IP**：VM内部IP（如 `192.168.138.128`）。
   - **虚拟机端口**：服务实际端口（如 `80`）。
4. **开放防火墙**：在宿主机“Windows防火墙”的“入站规则”中添加新规则，允许刚才设置的端口通过。 



## 宿主机和Linux 之间网络配置

1. vim  ~/.bashrc

   ```json
   export http_proxy="http://192.168.100.1:7890"
   export https_proxy="http://192.168.100.1:7890"
   ```

2.  source ~/.bashrc





## 用户组权限

1. 查询 所有组： getent  group    ,  查询对应用户组   id  <用户名>
2. 查看当前用户的分组：groups  <也可指定用户>
3. 删除该组： sudo  groupdel <组名称>
4. 用户没有sudo 权限，usermod -aG wheel yangkaihu
5. 修改文件用户组： chgrp  组名 文件















# 部署Nexue 私服

### 方案选型

| 方案              | 协议       | 特点                           | 适用场景             |
| :---------------- | :--------- | :----------------------------- | :------------------- |
| **Nexus3 OSS**    | EPL-1.0    | 功能全面，社区活跃，支持多格式 | **中小企业首选**     |
| Apache Archiva    | Apache 2.0 | 轻量，功能单薄                 | 个人/超小型团队      |
| JFrog Artifactory | 商业       | 功能强大，成本高               | 大型企业、全栈DevOps |

#### 硬件要求

| 资源 | 最低配置 | 推荐配置   |
| :--- | :------- | :--------- |
| CPU  | 2核      | 4核+       |
| 内存 | 4GB      | 8GB+       |
| 磁盘 | 20GB     | 100GB+ SSD |

#### 软件要求

- JDK：Nexus 3.70+ 版本需要 **JDK 17**，旧版本可用 JDK 8
- 操作系统：Linux（推荐）、Windows、macOS







### Linux 二进制部署（无 Docker 环境）

```markdown
# 1. 安装 JDK 21
# CentOS
yum install -y java-21-openjdk java-21-openjdk-devel


# 2. 下载并解压 Nexus  /opt/devtools/
wget https://download.sonatype.com/nexus/3/nexus-3.91.1-04-linux-x86_64.tar.gz
tar -zxvf nexus-3.91.1-04-linux-x86_64.tar.gz -C /opt/

# 创建软链接（方便后续升级）
sudo ln -s /opt/nexus-3.91.1-04 /opt/nexus

# 3. 创建运行用户并赋权
sudo useradd -r -d /opt/nexus -s /bin/bash nexus
sudo chown -R nexus:nexus /opt/nexus /opt/sonatype-work

# 4. 修改 JVM 参数（编辑 /opt/nexus-3.70.1-02/bin/nexus.vmoptions）
# -Xms4g -Xmx4g -XX:MaxDirectMemorySize=2g

# 5. 创建 systemd 服务
sudo cat > /etc/systemd/system/nexus.service << 'EOF'
[Unit]
Description=Nexus Repository Manager
After=network.target

[Service]
Type=simple
User=nexus
Group=nexus
ExecStart=/opt/nexus/bin/nexus run
ExecStop=/opt/nexus/bin/nexus stop
Restart=on-failure
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
EOF

# 6. 重新加载并启动
sudo systemctl daemon-reload
sudo systemctl reset-failed nexus
sudo systemctl start nexus

# 4. 查看状态
sudo systemctl status nexus

# 查看日志（确认没有报错）
sudo journalctl -u nexus -f

# 7. 获取初始密码
cat /opt/sonatype-work/nexus3/admin.password
```



### 访问与初始登录

- 访问地址：`http://服务器IP:8081`
- 默认用户名：`admin`
- 初始密码：查看 `admin.password` 文件（位置见上）

首次登录会要求修改密码，并询问是否开启匿名访问，建议**内网环境开启匿名读取权限**，简化客户端配置



### 远程仓库配置

#### 配置阿里云代理仓库（国内加速）

记住一个原则：**下载用组，上传用宿主。** 由于 Maven 中央仓库在国外，访问很慢，建议添加阿里云镜像作为代理：

1. 登录 Nexus 管理界面
2. 点击顶部齿轮图标（设置）→ **Repositories**
3. 点击 **Create repository** → 选择 `maven2 (proxy)`
4. 填写配置：
   - **Name**: `aliyun-maven`
   - **Remote storage**:    http://maven.aliyun.com/nexus/content/groups/public/
5. 点击 **Create repository**
6. 将 `aliyun-maven` 添加到 `maven-public` 仓库组中（编辑 `maven-public`，在 Member repositories 中移动）

#### 设置允许重复发布

在正式开发中，经常需要重复部署同一版本的构件。`maven-snapshots` 默认允许重复发布，无需修改。

- 进入 `maven-releases` 仓库
- 找到 **Hosted → Deployment policy**
- 选择 **Allow redeploy**



> 特别注意：
>
> 1. **检查 `aliyun-maven` 仓库类型**：
>    - 进入 **Server Administration and Configuration**（⚙️）→ **Repository** → **Repositories**
>    - 找到 `aliyun-maven`，查看其 **Type** 列
>    - 如果是 `proxy` 或 `group`，**不能直接 deploy**，需要创建另外一个 `hosted` 仓库



Nexus 仓库类型的核心设计决定的：

| 仓库类型               | 作用                                                         | 能否上传         |
| :--------------------- | :----------------------------------------------------------- | :--------------- |
| **Proxy（代理仓库）**  | 代理远程仓库（如 Maven 中央仓库），缓存下载的依赖，供内网使用。 | ❌ **不能**       |
| **Hosted（宿主仓库）** | 存储公司自己开发的组件、第三方非开源 Jar 等。                | ✅ **可以**       |
| **Group（仓库组）**    | 将多个仓库聚合，提供统一访问地址，方便下载。                 | ❌ 不能（仅聚合） |

> *"You can't upload artifacts to a proxy repository that's written in the Nexus docs."*
> *"代理仓库 Proxy 用于代理远程仓库，通过 nexus 访问其他公共仓库，不能保存自己上传的资源。"*

创建一个宿主仓库用于上传

- 点击 **Create repository** → 选择 **maven2 (hosted)**
- 填写：
  - Name: `maven-releases`（或你喜欢的名字）
  - Version policy: `Release`
  - Deployment policy: `Allow redeploy`（如果需要覆盖）
- 点击 **Create repository**



### Maven 客户端配置

#### 全局配置（settings.xml）

> **注意**：`<server>` 中的 `<id>` 必须与后续 `pom.xml` 中 `distributionManagement` 的 `<repository>` 的 `<id>` 一致。

```xml
<?xml version="1.0" encoding="UTF-8"?>
<settings xmlns="http://maven.apache.org/SETTINGS/1.0.0"
          xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
          xsi:schemaLocation="http://maven.apache.org/SETTINGS/1.0.0 
          http://maven.apache.org/xsd/settings-1.0.0.xsd">
    
    <!-- 1. 配置部署认证信息 -->
    <servers>
        <server>
            <id>nexus-releases</id>
            <username>admin</username>
            <password>你的密码</password>
        </server>
        <server>
            <id>nexus-snapshots</id>
            <username>admin</username>
            <password>你的密码</password>
        </server>
    </servers>
    
    <!-- 2. 配置镜像（可选，将所有请求指向私服） -->
    <mirrors>
        <mirror>
            <id>nexus</id>
            <mirrorOf>*</mirrorOf>
            <url>http://你的服务器IP:8081/repository/maven-public/</url>
        </mirror>
    </mirrors>
    
    <!-- 3. 配置仓库（可选，推荐通过 profile 配置） -->
    <profiles>
        <profile>
            <id>nexus</id>
            <repositories>
                <repository>
                    <id>nexus</id>
                    <url>http://你的服务器IP:8081/repository/maven-public/</url>
                    <releases>
                        <enabled>true</enabled>
                    </releases>
                    <snapshots>
                        <enabled>true</enabled>
                    </snapshots>
                </repository>
            </repositories>
            <pluginRepositories>
                <pluginRepository>
                    <id>nexus</id>
                    <url>http://你的服务器IP:8081/repository/maven-public/</url>
                    <releases>
                        <enabled>true</enabled>
                    </releases>
                    <snapshots>
                        <enabled>true</enabled>
                    </snapshots>
                </pluginRepository>
            </pluginRepositories>
        </profile>
    </profiles>
    
    <!-- 4. 激活 profile -->
    <activeProfiles>
        <activeProfile>nexus</activeProfile>
    </activeProfiles>
    
</settings>
```



#### 项目级别配置（不使用 mirror 时）

> 如果不想使用全局 mirror，可以在项目的 `pom.xml` 中直接配置仓库

```xml
<repositories>
    <repository>
        <id>my-nexus</id>
        <name>My Nexus Repository</name>
        <url>http://你的服务器IP:8081/repository/maven-public/</url>
        <releases>
            <enabled>true</enabled>
            <updatePolicy>daily</updatePolicy>
        </releases>
        <snapshots>
            <enabled>true</enabled>
            <updatePolicy>always</updatePolicy>
        </snapshots>
    </repository>
</repositories>

<pluginRepositories>
    <pluginRepository>
        <id>my-nexus</id>
        <url>http://你的服务器IP:8081/repository/maven-public/</url>
        <releases>
            <enabled>true</enabled>
        </releases>
        <snapshots>
            <enabled>true</enabled>
        </snapshots>
    </pluginRepository>
</pluginRepositories>
```



### 部署项目到私服

#### 在项目的 pom.xml 中配置分发地址

> **注意**：`<repository>` 的 URL **不能**是 `maven-public` 的地址，必须指定具体的宿主仓库。

```xml
<!-- 项目基本信息（必须） -->
<groupId>com.yourcompany</groupId>
<artifactId>your-project</artifactId>
<version>1.0.0</version>
<!-- 或快照版本：<version>1.0.0-SNAPSHOT</version> -->

<!-- 分发管理 -->
 <distributionManagement>
        <repository>
            <id>nexus-releases</id>
            <name>netcoding-x</name>
            <url>http://192.168.100.101:8081/repository/netcoding-x</url>
        </repository>
        <snapshotRepository>
            <id>nexus-snapshots</id>
            <name>Snapshots Repository</name>
            <url>http://192.168.100.101:8081/repository/maven-snapshots</url>
        </snapshotRepository>
    </distributionManagement>
```



#### 执行部署命令

```
mvn clean deploy
```

- 如果版本号以 `-SNAPSHOT` 结尾，会上传到 `maven-snapshots`
- 否则上传到 `maven-releases`

部署成功后，可以在 Nexus 管理界面查看已上传的构件。





### 在目标项目中配置并使用

>  其他开发者配置好 Maven 的 `settings.xml`（第五步）后，直接在 `pom.xml` 中添加依赖即可：
>
> Maven 依赖由三个坐标（GAV）唯一定位：`groupId`、`artifactId` 和 `version`。这个信息就在你**上传时使用的 `pom.xml`** 文件中。请打开这个文件，找到 `<project>` 标签下的这三个属性：



#### 方案一：全局配置（推荐）

修改 Maven 的 `settings.xml` 文件（通常在 `~/.m2/` 或 Maven 安装目录的 `conf/` 下），添加一个指向你私服仓库组的镜像。这是最优雅的方式，配置一次，所有项目都能从私服下载依赖，无需逐个修改 `pom.xml`。

xml （推荐如下使用maven-public）

```
<mirrors>
    <mirror>
        <id>nexus-private</id>
        <mirrorOf>*</mirrorOf>
        <name>Nexus Private Repository</name>
        <!-- 使用仓库组地址，它聚合了多个仓库 -->
        <url>http://192.168.100.101:8081/repository/maven-public/</url>
    </mirror>
</mirrors>
```



> 这里使用 `maven-public`（仓库组地址）而不是 `netcoding-x`。仓库组通常由你的 Nexus 管理员预先配置，它聚合了 `netcoding-x` 等宿主仓库和 `aliyun-maven` 等代理仓库，是最佳的对外统一入口。

#### 方案二：单项目配置（仅当前项目生效）

在你的**目标项目**的 `pom.xml` 中，添加 `<repositories>` 标签，告诉 Maven 去你的私服下载依赖。

xml

```
<repositories>
    <repository>
        <id>nexus-private</id>
        <url>http://192.168.100.101:8081/repository/maven-public/</url>
        <releases>
            <enabled>true</enabled>
        </releases>
        <snapshots>
            <enabled>false</enabled> <!-- 如果是正式版，通常关掉快照 -->
        </snapshots>
    </repository>
</repositories>
```



#### 最后：添加依赖声明

完成上述任一配置后，在你的**目标项目**的 `pom.xml` 的 `<dependencies>` 标签内，添加你刚才找到的坐标：

xml

```xml
<dependency>
    <groupId>com.captcha.api</groupId>
    <artifactId>captcha-api</artifactId>
    <version>1.1.0</version>
</dependency>
```

保存后，Maven 就会自动从你的 Nexus 私服 (`netcoding-x` 仓库) 下载这个依赖了。Maven 会先从本地仓库查找，如果没有则请求私服，私服会缓存构件供后续使用。





### 手动上传第三方 JAR

如果遇到 Maven 仓库中没有的第三方 JAR（如 Oracle JDBC 驱动），可以通过 Nexus Web 界面上传：

1. 登录 Nexus 管理界面
2. 点击 **Upload** 按钮
3. 选择目标仓库（如 `maven-releases`）
4. 填写 GAV 坐标（groupId、artifactId、version）
5. 选择 JAR 文件并上传



### 总结

> Nexus 私服的核心工作流程： **Maven 客户端 → Nexus 私服 → 远程公共仓库**
>
> - 你要把这个项目当作“类库”给别人用，打包时**绝对不能**用 `spring-boot-maven-plugin`。应该用普通jar `maven-jar-plugin`   或者 **`maven-shade-plugin`**：专为**制作库的 FatJar** 设计，它会将所有依赖的类**重命名后直接解压**到你的 Jar 根目录下，并且不会创建任何特殊结构。这样，Maven 就能读取到所有类了
>
>   ```xml
>   <plugin>
>       <groupId>org.apache.maven.plugins</groupId>
>       <artifactId>maven-shade-plugin</artifactId>
>       <version>3.5.0</version>
>       <executions>
>           <execution>
>               <phase>package</phase>
>               <goals>
>                   <goal>shade</goal>
>               </goals>
>           </execution>
>       </executions>
>   </plugin>
>   ```
>
>   
>
> - 同时，在要被引入的依赖源码中 需要配置自动配置类, 这样做的目的是在引入maven 后， 就不用手动去获取bean 对象了
>
> - ```java
>   package com.captcha.api.config;
>                                       
>   import org.springframework.context.annotation.ComponentScan;
>   import org.springframework.context.annotation.Configuration;
>                                       
>   @Configuration
>   @ComponentScan("com.captcha.api")
>   public class CaptchaAutoConfiguration {
>   }
>   ```
>
> - 创建清单文件： `src/main/resources/META-INF/spring/` 目录下，创建一个名为 `org.springframework.boot.autoconfigure.AutoConfiguration.imports` 的文件。名字必须是这个，且不能显示添加后缀.txt.  
>
>   同时，该文件内容 是： com.captcha.api.config.CaptchaAutoConfiguration

1. **修改 `pom.xml`**
   检查你的 `pom.xml`，找到 `spring-boot-maven-plugin` 相关配置，**直接删除或注释掉**，或者把它替换成普通的 `maven-jar-plugin`（更简单的方法是：如果你的 `pom.xml` 是 `spring-boot-starter-parent`，直接注释掉 `spring-boot-maven-plugin` 就行）。

1. **重新打包**
   在项目根目录执行：

   bash

   ```
   mvn clean package
   
    <!-- 普通 JAR 插件 -->
           <plugin>
               <groupId>org.apache.maven.plugins</groupId>
               <artifactId>maven-jar-plugin</artifactId>
               <version>3.3.0</version>
               <configuration>
                   <classifier>api</classifier>
               </configuration>
           </plugin>
   ```

   

   这次打出来的 JAR 包会小很多，内部结构也会是正常的目录格式。

2. **重新上传到 Nexus**
   把新打的包上传到 `netcoding-x` 仓库，**记得升级版本号**（比如改成 `1.1.1`），用新坐标重新引入。

3. **在你的业务项目中更新依赖**
   把版本号改成新的，重新刷新 Maven。

流程步骤： 

1. **下载依赖**：客户端请求私服 → 私服有则直接返回 → 没有则从远程仓库下载并缓存
2. **部署构件**：客户端执行 `mvn deploy` → 上传到私服的宿主仓库
3. **团队共享**：其他开发者从同一私服拉取，实现局域网加速

搭建完成后，你的项目就成为了一个 Maven 仓库地址，团队成员只需在 `pom.xml` 中配置依赖即可使用。

如果需要进一步了解 Nexus 的权限管理、LDAP 集成或备份策略，请告诉我！

































































































# Node配置和安装

Node提供了运行javaScript环境和平台而npm提供了管理这个平台上使用的代码库（包）的工具

官方人员意识到这一点，将 Npm 安装集成到了 Node，也就是说现在你只需要安装一个 Node，就同时安装了 Npm。

[NPM 介绍](https://dkvirus.gitbooks.io/-npm/content/chapter1.html)    [NPM 版本](https://www.npmjs.com/package/npm?activeTab=versions)   [华为开源镜像库](https://mirrors.huaweicloud.com/home)

## 下载[NVM](https://nvm.uihtm.com/)   或者 [地址1](https://github.com/coreybutler/nvm-windows/releases)

> 下载nvm包管理器: [点击下载](https://github.com/coreybutler/nvm-windows/releases); 并自定义目录下安装，在nvm 目录下 setting.text 文件加入淘宝镜像：

```markdown
 nvm  node_mirror  https://npmmirror.com/mirrors/node/  
 nvm npm_mirror  https://npmmirror.com/mirrors/npm/ 
```

## 设置registry地址

> registry = "http://registry.npmmirror.com/"  ||  npm config set registry http://registry.npmmirror.com/

一般情况，安装npm 时，默认会 在C:\Users\yangkaihu 目录下生成一个.npmrc  文件，该文件便是 npm  的 镜像文件

2. 管理员cmd 模式开启node管理版本功能: nvm on , 之后便可以下载 nvm install [版本号];使用指定nodejs 版本：nvm use [版本号]

3. 如果在下载某个版本时用的不是指定的镜像源，也可以在下载时直接指定镜像源：

 ```markdown
 npm install  --registry=https://registry.npmmirror.com  [版本号]
 ```

## 配置 Node 环境变量

* 配置nvm 变量：NVM_SYMLINK  ： D:\Program Files\nodejs   和  NVM_HOME：D:\nvm
* 在安装nodejs 路径下 分别创建node_global(存放全局包的下载)、node_cache 并进行如下步骤： 

```markdown
○ 以管理员方式运行cmd: 
	§ npm config set prefix "D:\Program Files\nodejs\node_global"
	§ npm config set cache "D:\Program Files\nodejs\node_cache"
  可以使用npm config  get 或者 npm config list   或者 npm config get registry  查看是否设置成功
```

 - 配置环境变量：和 JavaJDK 一样:
      新建：NODE_PATH；"输入自己安装的nodejs文件的存储路径
      		测试： 输入npm install express -g


## nvm查看node的版本

- nvm list 命令 - 显示版本列表

```shel
nvm list // 显示已安装的版本（同 nvm list installed）
nvm list installed // 显示已安装的版本
nvm list available // 显示所有可以下载的版本

```

## nvm 常用指令

```shell
$ nvm version         // 查看nvm版本
$ nvm install 4.6.2   // 安装node4.6.2版本（附带安装npm）
$ nvm uninstall 4.6.2 // 卸载node4.6.2版本
$ nvm list            // 查看node版本
$ nvm use 4.6.2       // 将node版本切换到4.6.2版本
$ nvm root　　　　     // 查看nvm安装路径 
$ nvm install latest  //下载最新的node版本和与之对应的npm版本
```







***



# React 工程化 

## JSX 渲染底层逻辑

**第一步：** 

​     把编写的jsx 语法，编译为虚拟**DOM对象** （框架内部构件的一套对象体系），基于这些属性描述出来，所构建视图中的DOM节点的相关特征

- 基于该语法包 

  ```json
  "bable": {
    "presets": [
      "react-app"
       ]
    }
  ```

- 再把creatElement 方法执行，创建出虚拟DOM对象

  ```jsx
  jsx 语法
  
  < >
     <h2 className="title" style={styObj}>hello world</h2>
     <div className="box">
              <span>{x}</span>
              <span>{y}</span>
     </div>
  </>
  
  编译为函数
  
  React.createElement(React.Fragment,null,React.createElement(
      "h2", { className: "title", style: sty0bj },  "\u73E0\u5CF0\u57F9\u8BAD"
  ),
  React.createElement( "div",{ className: "box"},
                      React.createElement("span", null, x), 
                      React.createElement( "span", null,  y))
  );
  
  渲染为虚拟DOM
  
  virtualDOM ={
     $$typeof: Symbol(react.element),
     ref: null,
     key: null,
     type: 标签名 或者组件
    // 存储了元素的相关属性 &&  字节点信息
     props:{
           元素的相关信息
           children: 子节点信息，若没有子节点则没有这属性
        }
  }
  
  把虚拟DOM 渲染为 真实DoM 
  v18
    const root=ReactDOM.createRoot(document.getElementById('root'));
    root.render(
      <>
      
      </>
  );
  ```

**第二步**：把虚拟DOM 渲染为真实DOM（浏览器页面中最后 渲染出视图，让用户看见的ODM 元素）

> 补充说明： 第一次渲染页面是直接从虚拟DOM -> 真实DOM，但是后期视图更新的时候，需要经过一个DOM-DIFF 的对比，计算出补丁包PATCH （也就是两次视图差异部分）进行渲染

1. 第一次渲染完成后， 保存 虚拟DOM 缓存=> oldVirtualDOM
2. 按照最新的数据，把jsx重新编译为 ‘全新的virtualDom’ (全部重新编译一遍)，拿新的虚拟DOM 和之前缓存起来的虚拟DOM 进行对比 -> DOM-DIFF , 之后生成-> PATCH 补丁包， 再把该补丁包渲染



> 总结： jsx 语法通过调用语法包编译并创建createElement，然后执行该函数生成虚拟DOM ，最后通过render 将 虚拟DOM 渲染为真实DOM

## props 基本认识



- **props :** **属性是只读属性，不可以修改，原理是props 对象被冻结了**
  - 关于对象的规则设置
    - 冻结对象： Object.freeze(obj); 检查是否被冻结： Object.isFrozen(obj) => true/false
      - 被冻结对象，不能修改成员值、不能新增成员、删除现有成员、给成员做劫持 ( Object.defineProperty)
    - 密封
      - 检查被密封: Object.seal(obj) ; 检查是否被密封： Object.isSealed(obj)可以修改，其他操作不可做
    - 不可拓展； 把对象设置为不可拓展： Object.preventExtensions(obj)
      - 检查是否可拓展： Object.isExtensible(obj)
        - 被设置不可拓展对象： 除不能新增成员，其余的擦欧总都可以处理
- 作用： 父组件{index.jsx} 调用子组件{DemonOne.jsx}的时候，可以基于属性，把不同的信息传递给子组件，子组件接收响应的属性值，呈现不同的效果，让组件的复用性增强
  - 虽然对于传递过来的属性，不能直接修改，但是可以做一些规则校验
    - 通过把函数当作对象，设置静态的私有属性方法，来给其设置属性的校验规则
      - 通过函数组件.defaultProps = {} 设置
      - 设置其他规则，例如： 数据值格式、是否必传...... 依赖于这个插件 ： prop-types
        - 对应官网： [props](https://github.com/facebook/prop-types)
  - 被冻结对象，即是不可拓展，也是密封的，同理，被密封的对象，也是不可拓展的

## 插槽处理机制										

> 1. 传递数据值： 用属性
>2. **传递HTML结构： 用插槽**
> 
> - 工作原理：在 < Card > 和 < /Card > 之间的所有内容（元素、文本、甚至其他组件）都会被捆绑起来，作为一个**props.children**传递给Card 组件

JSX 中通过 {children} 决定这些内容应该被放置在何处。

- 这里放置的位置如何？ 需要将传递过来的children 做一个类型转化，React 内部提供了该功能
  - React 的实现方式是通过普通的 props 传递 JSX 元素，通过转化为数组通过下标定义
    - 你可以将任何 JSX 元素作为普通的 prop 传递给组件。这为你提供了极大的灵活性来定义多个“具名插槽”（如 header、body、footer）

```jsx
children = React.Children.toArray(children)
```

```jsx
// 定义组件 - Card.js
function Card({ children }) {
  return (
    <div className="card">
      <div className="card-content">
        {children} {/* 这就是“插槽”的位置 */}
      </div>
    </div>
  );
}

// 使用组件 - App.js
function App() {
  return (
    <Card>
      <h2>这是标题</h2> {/* 这些内容会作为 `children` 传入 Card 组件 */}
      <p>这是一些描述性的文字，会被注入到 Card 组件的 children 位置。</p>
    </Card>
  );
}
```

## 类组件

类组件的生命周期： 组件的挂载 -> 组件的更新 -> 组件的卸载 

- Mounting(挂载)：已插入真实 DOM
  - **`constructor(props)`**
    初始化 `state`、绑定方法（现代写法常用箭头函数自动绑定，可省略手动 bind）。
  - **`static getDerivedStateFromProps(props, state)`**
    **静态方法**。根据 `props` 衍生 `state`（谨慎使用！易引发反模式）。返回新 `state` 对象或 `null`。**每次渲染前调用**（含初始挂载）。
  - **`render()`**
    **唯一必需方法**。返回 JSX，应为纯函数（无副作用）。
  - **`componentDidMount()`**
    DOM 已插入。**发起请求、订阅、操作 DOM、设置定时器** 的标准位置。
- Updating(更新)：正在被重新渲染
  - **`static getDerivedStateFromProps()`**
    同挂载阶段逻辑（`props` 或 `state` 变化时触发）。
  - **`shouldComponentUpdate(nextProps, nextState)`**
    性能优化关键！返回 `false` 可跳过本次渲染（**`PureComponent` 会自动浅比较**）。
  - **`render()`**
    重新计算 UI。
  - **`getSnapshotBeforeUpdate(prevProps, prevState)`**
    **DOM 更新前**捕获信息（如滚动位置），返回值作为第三参数传入 `componentDidUpdate`。
  - **`componentDidUpdate(prevProps, prevState, snapshot)`**
    DOM 已更新。**操作更新后 DOM、条件性发起请求**（务必比较 `prevProps` 避免死循环）
- Unmounting(卸载)：已移出真实 DOM!
  - **`componentWillUnmount()`**
    **清理副作用**：清除定时器、取消订阅、移除事件监听等。防止内存泄漏！
- 错误处理阶段
  - **`static getDerivedStateFromError(error)`**
    渲染降级 UI（如错误提示页）。
  - **`componentDidCatch(error, errorInfo)`**
    记录错误日志（上报监控系统）。

⚠️ 重要废弃/不安全方法（React 16.3+）

| 原方法                      | 状态     | 替代方案                                                 |
| :-------------------------- | :------- | :------------------------------------------------------- |
| `componentWillMount`        | **废弃** | 逻辑移至 `constructor` 或 `componentDidMount`            |
| `componentWillReceiveProps` | **废弃** | 用 `getDerivedStateFromProps` 或 `useEffect`（函数组件） |
| `componentWillUpdate`       | **废弃** | 用 `getSnapshotBeforeUpdate` + `componentDidUpdate`      |

废弃原因： 在v15的版本，更新过程是同步的，往往一个主线程长时间被占用，会导致页面性能问题；**React Fiber的机制:** 利用浏览器 `requestIdleCallback` 将可中断的任务进行分片处理，每一个小片的运行时间很短，这样唯一的线程就不会被独占



****



# Hooks 函数

## 状态管理

在 React 函数组件中，闭包是 JavaScript 的核心特性，而非 React 的缺陷。它导致“事件处理函数捕获的是定义时的 state 快照”，这是理解 useState 行为的关键。以下用最简示例精准解析：



> 🔑 闭包本质一句话
>
> **每次组件渲染 = 生成全新作用域**
> 该次渲染中定义的函数（如事件处理）会“记住”此作用域内的所有变量（含 state），形成**独立闭包**。后续 state 更新不会影响已捕获的旧值，Render（协调） + Commit（提交） = 完整渲染周期

比如这里的定时任务三秒后该handle 方法已经执行完毕（一个闭包），并提交更新视图:

```tsx
    const [x, setX] = useState(0)
    console.log('视图更新渲染' )
    const handle = () => {
        console.log('[点击时] 当前 count =', x); // 捕获点击瞬间的 count
        setTimeout(() => {
            setX(x + 1); // ❌ 闭包陷阱：count 始终是点击时的旧值
            console.log('[3秒后] 使用的 count =', x);
        }, 3000);

    }
```



React组件分类: 

- **函数组件**
  - **不具备 :   “状态、ref、周期函数”等内容**,第一次渲染完毕后,无法基于组件内部的操作来控制其更新,因此称之为静态组件!
  - 但是具备属性及插槽,父组件可以控制其重新渲染,渲染流程简单,渲染速度较快!  基于FP(函数式编程)思想设计,提供更细粒度的逻辑组织和复用!
- **类组件**
  - **具备:  “状态、ref、周期函数、属性、插槽”等内容**,可以灵活的控制组件更新,基于钩子函数也可灵活掌控不同阶段处理不同的事情!
  - 渲染流程繁琐,渲染速度相对较慢!基于OOP(面向对象编程)思想设计,更方便实现继承等!



### setState 进阶（类组件）✅

> 在 React 中，**`setState` 仅适用于类组件（Class Components）**，用于安全、高效地更新组件内部状态
>
> | 场景                              | 说明                                                         |
> | :-------------------------------- | :----------------------------------------------------------- |
> | **类组件中需要更新 `this.state`** | 唯一合法使用场景（如表单输入、异步数据加载后更新）           |
> | **需在状态更新后执行逻辑**        | 使用 `setState(updater, callback)` 的回调参数                |
> | **依赖前一状态计算新值**          | 使用函数式更新：`setState(prev => ({ count: prev.count + 1 }))` |

**this.setState({partialState},{callback})**

- **partialState**: 支持局部状态更改 

- **callback**: 在状态更改/视图更新完毕后执行（也可以说只要执行了setState， callback 一定会执行）

  - callback 发生在componentDidUpdate 周期函数之后（componentDidUpdate 会在任何状态更改后都触发执行，而回调函数方式，可以在指定状态更新后处理）
  - 特殊，即使我们基于shouldComponentUpdate阻止了状态/视图更新，componentDidUpdate 周期函数肯定不会执行，但是我们设置的这个Callback 回调函数依然会被触发执行

  ```jsx 
  this.setState({
      x:100  // 不论总共有多少状态，我们只修改了x,其余的状态不动
  })
  ```

  ```jsx
  class Demo extends React.Component {
    state={
        x:10,
        y:4,
        z:1
    };
    handle=()=>{
        let{x,y,z} = this.state;
        this.setState({x:x+1});
        console.log(x);
        this.setState({y:y+1});
        console.log(y);
        this.setState({z:z+1});
        console.log(z);
    }
    render() {
        console.log("视图渲染")
        let {x,y,z} = this.state;
        return<div>
            x:{x}   -   y:{y}   -   z:{z}
            <br/>
            <button onClick={this.handle}>按钮</button>
        </div>
    }
  }
  ```



如上 9 ~15行代码；当触发事件调用到该处函数时， 不会立即更新状态和视图而是将他加入到更新队列中，**当上下文中的代码都处理完毕后**，才会让更新队列中的任务，统一渲染或者更新一次（批处理）：

 重要注意事项（类组件专属）

1. **异步与批量更新**
   `setState` 可能异步执行（合成事件/生命周期中），**切勿依赖 `this.state` 立即生效（上下文处理完毕后，才更新队列）**
   → 始终用函数式更新：`setState(prev => ...)`
2. **禁止在 `render` 中调用**
   会导致无限循环渲染（React 18+ 会抛出错误）
3. **浅合并特性**
   `setState({ a: 1 })` 不会覆盖 `state.b`，但嵌套对象需手动展开
4. **回调参数替代 `componentDidUpdate`** （就算componentDidUpdate` 被暂停了，callback 也可以回调）
   适合更新后立即操作 DOM（如滚动定位）

| 阶段 | 生命周期                          | 说明                                     | ⚠️ 关键注意事项                                               |
| ---- | --------------------------------- | ---------------------------------------- | ------------------------------------------------------------ |
| 1    | `static getDerivedStateFromProps` | 每次渲染前调用（含 setState 触发的更新） | ❌ 禁止调用 `setState`（静态方法，设计上通过返回对象更新 state） |
| 2    | `shouldComponentUpdate`           | 决定是否继续更新（性能优化关键）         | ❌ 禁止调用 `setState`（会触发无限循环） ✅ 返回 `false` 可跳过后续所有流程 |
| 3    | `render`                          | 生成新的 Virtual DOM                     | ❌ 绝对禁止调用 `setState`（React 会抛出 `Cannot update during an existing state transition` 错误） |
| 4    | `getSnapshotBeforeUpdate`         | DOM 更新前捕获快照（如滚动位置）         | ❌ 禁止调用 `setState`（React 会警告：`Cannot update state in getSnapshotBeforeUpdate`） |
| 5    | `componentDidUpdate`              | DOM 已更新，可执行副作用                 | ✅ 可调用 `setState`，但必须加条件判断 ❌ 无条件调用 → 无限循环 |
| 6    | `setState(updater, callback)`     | 回调在 `componentDidUpdate` 之后执行     | ✅ 安全获取更新后 DOM 状态                                    |

当我们需要根据前两个参数更新后的值作为第三个参数的值时，这个时候react 提供了一个方法， 来自于 react-dom 中解构出来的 **flushSync**

- flushSync: 可以刷新 "updater 更新队列",**强制中断当前批量更新上下文，同步执行并提交更新到 DOM**！！！

核心机制澄清（破除误解

| 误解说法            | 正确解释                                                     |
| :------------------ | :----------------------------------------------------------- |
| “立刻批处理一次”    | ❌ **打断批处理**：强制清空当前更新队列中 `flushSync` 回调内的更新，并**立即同步渲染** |
| “刷新 updater 队列” | ⚠️ **仅清空回调内更新**：仅处理 `flushSync` 回调中触发的更新，外部更新仍按原批量逻辑执行 |
| “安全高效”          | ⚠️ **阻塞主线程**：同步执行 → 阻塞浏览器渲染/用户交互，滥用会导致卡顿 |

关键行为演示（React 18+）

```jsx
import { flushSync } from 'react-dom';

function Demo() {
  const [count, setCount] = useState(0);
  const divRef = useRef(null);

  const handleClick = () => {
    // 普通更新（加入批量队列）
    setCount(1); 
    
    // ❗ flushSync 强制中断批量：
    flushSync(() => {
      setCount(2); // 立即同步渲染 → DOM 更新为 2
    });
    
    // 此时可安全读取更新后的 DOM
    console.log(divRef.current.textContent); // 输出 "2"
    
    // 外部更新（count=1）被推迟到 flushSync 之后执行
    // 最终 DOM 显示 "1"（因后续更新覆盖）
  };

  return (
    <div ref={divRef} onClick={handleClick}>
      {count}
    </div>
  );
}
```

```sequence


    participant  用户点击
    participant  React 批量上下文
    participant  flushSync
    participant  DOM
    
    用户点击->React 批量上下文: 触React 批量上下文 handleClick
    React 批量上下文->>React 批量上下文: setCount(1) → 入队（待批量）
    React 批量上下文->>flushSync: flushSync(() => setCount(2))
    flushSync->>DOM: 立即同步渲染 count=2
    flushSync-->>React 批量上下文: 返回（DOM 已更新）
    React 批量上下文->>React 批量上下文: 读取 DOM（此时为 2）
    React 批量上下文->>DOM: 批量处理剩余更新（count=1）
    Note over DOM: 最终显示 1（被覆盖）
```



**废弃生命周期警告**：
使用 `UNSAFE_componentWillReceiveProps` 等方法会触发控制台警告，且 **React 19 可能彻底移除**。迁移指南：

- 用 `getDerivedStateFromProps` 替代 `componentWillReceiveProps`
- 用 `getSnapshotBeforeUpdate` + `componentDidUpdate` 替代 `componentWillUpdate`

#### 各生命周期中调用 `setState` 安全指南

| 生命周期               | 是否可调用`setState`  | 原因/风险                                                    |
| :--------------------- | :-------------------- | :----------------------------------------------------------- |
| `constructor`          | ❌                     | 组件未挂载，`this.state` 未初始化                            |
| `componentDidMount`    | ✅（需条件）           | 安全，但会触发额外渲染（通常可接受）                         |
| `componentDidUpdate`   | ✅（**必须条件判断**） | 无条件调用 → 无限循环（例：`if (prevProps.id !== this.props.id)`） |
| `componentWillUnmount` | ❌                     | 组件即将销毁，更新无意义且可能报错                           |
| 事件处理函数           | ✅                     | React 18+ 自动批量更新，安全高效                             |
| `setTimeout`/Promise   | ✅（React 18+）        | React 17- 需 `unstable_batchedUpdates` 手动批量              |

#### 经典陷阱与解决方案

```jsx
// ❌ 陷阱1：componentDidUpdate 无限循环
componentDidUpdate() {
  this.setState({ count: this.state.count + 1 }); // 每次更新触发新更新！
}

// ✅ 修复：添加条件判断
componentDidUpdate(prevProps, prevState) {
  if (prevState.count !== this.state.count) {
    this.setState({ log: `Updated to ${this.state.count}` }); // 安全
  }
}

// ❌ 陷阱2：render 中调用 setState
render() {
  this.setState({ flag: true }); // React 抛出错误！
  return <div>...</div>;
}

// ✅ 正确：在事件中更新
handleClick = () => this.setState({ flag: true });
```

#### 终极总结

1. **`setState` 本身不直接“设计”生命周期**，而是**触发更新流程**，由 React 调度器按规范执行生命周期链

2. **安全调用 `setState` 的位置**：

   - ✅ 事件处理函数、定时器（React 18+）
   - ✅ `componentDidMount`（谨慎）
   - ✅ `componentDidUpdate`（**必须条件判断**）

3. **现代开发强烈建议**：

   > 🌐 **新项目请使用函数组件 + Hooks**
   >
   > - 用 `useEffect` 替代 `componentDidMount`/`Update`/`Unmount`
   > - 用 `useState` 替代 `setState`
   > - 逻辑更清晰，无生命周期陷阱
   >   （React 官方文档已将 Hooks 作为默认方案）

理解 `setState` 与生命周期的交互，是维护遗留类组件的关键；但面向未来，**掌握 Hooks 是现代 React 开发的必备能力**。



### useState 进阶（函数组件）✅	



> 在函数组件中使用状态**，**并且后期基于状态的修改，可以让组件更新，类似于类组件中的setState**； 他执行于 组件加载完之后， 该干些什么
>
> let [state,setState] = useState(initialValue);   返回一个state,以及更新state 的函数
>

- 执行useState，传递的initialValue （初始状态，可以是任意类型；如果是函数，则会在初始渲染时执行其返回值）是初始状态值，返回结果是一个数组：[状态值，修改状态的方法]

  - state变量存储的是获取的当前状态值
  - setState()变量存储的是修改状态的方法，并且会通知视图更新


**注意：`setState` 本身是异步的，在同一个同步事件中多次调用 `setState` 会被合并（批处理），只触发一次渲染。**

- `useState` 的 **setter（如 `setX`）调用是同步的**，但 **组件重新渲染是异步调度的**。这是 React 精心设计的机制，需精准理解“同步入队”与“异步渲染”的区别

-   也就是说，在同步中多次调用setState，第一次他会把需要更新 值放在更新队列中，直到函数的上下文执行完毕才统一更新更新队列，并通知视图渲染    
  - ​    可以使用flusySync（）强制 更新当前更新队列

#### useState处理机制



> 函数组件的每一次渲染（或者更新），都是把**函数重新执行**，产生全新的“私有上下文”
>
> - 内部的代码都需要重新执行一次，涉及到的函数需要重新构建，这些函数的作用域（私有上下文）是**每一次执行的DEMO 产生的闭包** 
>   -   setState(5)，一般都是直接替换，不合并对象
>   -   setCount(c => c+1)  解决了闭包问题     **优先函数式更新**：`setCount(c => c + 1)` 避免闭包陷阱
> - 每一次执行DEMO 函数，也会把useState 重新执行。
>   - 执行useState，只有第一次，设置的初始值会生效，其余以后再执行，获取的状态都是最新的状态值
>   - 返回的修改状态的方法，每一次都是返回一个新的     
>
> （图示）https://raw.githubusercontent.com/Hashmite/PicGo/main/img/20251209204817802.png

#### 内部工作机制（基于 Fiber 架构）

React 16.8+ 引入 Hooks 后，函数组件的状态由 **Fiber 节点** 上的 `memoizedState` 属性维护。每个 Hook 在 Fiber 上以**单向链表**的形式存储：

- 首次渲染时，React 会按调用顺序依次创建 Hook 对象，并挂载到 Fiber 的 `memoizedState` 上。（也叫更新队列），与组件实例解耦
- `dispatch` 本质是向更新队列推入 action，触发 **Scheduler 调度**
- 批量更新由 **React 事件系统 + Scheduler** 协同控制
- 每个 Hook 对象包含：
  - `memoizedState`：当前状态值。
  - `queue`：指向更新队列（环形链表），存放待处理的 `setState` 动作。
  - `next`：指向下一个 Hook。

**关键点**：Hooks 的调用顺序必须稳定，否则会导致状态错乱（这也是为什么不能在条件、循环中调用 Hooks）。

基本源码原理如下代码： 

```js
var _state;
function useState(initialValue){
    if(typeof  _state === "undefined") _state = initialValue;
    var setState=function setState(value){
        _state=value;
    };
    return [_state,setState];
}
```

组件如何也跟随topbar 的主题切换而切换呢？请优化代码并输出结果

#### 同步异步处理

`useState` 的 **setter（如 `setX`）调用是同步的**，但 **组件重新渲染是异步调度的**。这是 React 精心设计的机制，需精准理解“**同步入队**”与“**异步渲染**”的区别：

| 操作                      | 同步/异步  | 说明                                               | 验证方式                                  |
| :------------------------ | :--------- | :------------------------------------------------- | :---------------------------------------- |
| **调用 `setX(newValue)`** | ✅ **同步** | 立即将更新推入 React 内部队列，标记 Fiber 需更新   | `console.log('setter executed')` 立即输出 |
| **当前作用域读取 `x`**    | ❌ **不变** | 函数组件是闭包快照，`x` 仍是本次渲染的旧值         | `setX(2); console.log(x)` 仍输出 1        |
| **组件重新渲染**          | ⏳ **异步** | 由 Scheduler 在微任务/宏任务中调度（受批处理影响） | `useEffect` 中才能看到新值                |
| **DOM 更新完成**          | ⏳ **异步** | 渲染后协调 Virtual DOM → 提交真实 DOM              | `useEffect` 执行时 DOM 已更新             |

 执行useState: 把需要的状态信息都放在对象中统一管理

- 执行setState方法的时候，传递的是啥，就把状态“整体”改为啥值，并不会象类组件中的this.setState 一样，支持部分状态的更新
  -   处理办法就是，将存储的值进行解构出来，通常 这样写  …state   
  -   官方的建议是： 需要多个状态，就把useState执行多次即可  

```tsx
 console.log('视图更新渲染')
    const [x, setX] = useState(10)
    const [y, setY] = useState(20)
    const [z, setZ] = useState(30)

    const handle=()=>{
        setX(x + 1);
        setY(y + 1);
       
        setZ(z + 1);
    }
```

1. 上述执行handle  方法，实际上因为useState 是异步函数，所以 上诉代码中的setXxx被执行后，被依次将值放在了更新队列中，当当前方法或者函数执行完毕后 更新 更新队列并通知视图渲染数据

   -  如果需要单独更新某个值实现同步更新，可以使用 

   - ```tsx
     flushSync(()=>{
         // 需要同步的状态值设置  
     })
     ```

   - 该方法的作用就是执行flushSync ，并立刻刷新更新队列并通知视图渲染

2. 在react16 中, 也和this.setState一样，放在合成事件&周期函数中，都是异步的操作，但是放在其他的异步操作中，（列如： 定时器，手动绑定的事件中等，它是同步的）

🌐 批处理机制（决定“渲染次数”的关键）

| React 版本    | 事件回调内 | setTimeout/Promise | 原生事件   | 说明                       |
| :------------ | :--------- | :----------------- | :--------- | :------------------------- |
| **React ≤17** | ✅ 1 次渲染 | ❌ 多次渲染         | ❌ 多次渲染 | 仅 React 事件内批处理      |
| **React 18+** | ✅ 1 次渲染 | ✅ **1 次渲染**     | ✅ 1 次渲染 | **自动批处理（所有上下文** |

```tsx
// React 18+：以下仅触发 1 次渲染（count = 3）
setTimeout(() => {
  setCount(c => c + 1); // 1
  setCount(c => c + 1); // 2
  setCount(c => c + 1); // 3
}, 100);
```



🆚 与类组件 `setState` 对比

| 特性                       | `useState`setter         | `this.setState`(类组件)             |
| :------------------------- | :----------------------- | :---------------------------------- |
| **调用行为**               | 同步入队                 | 同步入队                            |
| **当前 state 读取**        | 闭包快照（不变）         | `this.state` 仍为旧值（需回调获取） |
| **对象更新**               | ❌ 不合并（需手动展开）   | ✅ 浅合并                            |
| **批处理范围 (React 18+)** | 所有上下文               | 所有上下文                          |
| **获取新值方式**           | `useEffect` / 函数式更新 | 回调函数 / `componentDidUpdate`     |

> 💡 **关键共识**：
> **“不能立即读取新 state” 的本质是函数组件的闭包特性 + 渲染异步性，而非 setter 本身异步**
> （类组件同理：`this.setState({a:1}); console.log(this.state.a)` 仍为旧值）

🚨 常见误区澄清

| 误区                           | 正确解释                                                     |
| :----------------------------- | :----------------------------------------------------------- |
| “`setX` 是异步函数”            | ❌ `setX` 是同步函数，立即返回（无 Promise）                  |
| “多次 `setX` 会多次渲染”       | ❌ React 18+ 自动批处理 → **仅 1 次渲染**                     |
| “用 `await setX` 能获取新值”   | ❌ `setX` 不返回 Promise，`await` 无效                        |
| “`flushSync` 让 `setX` 变同步” | ⚠️ `flushSync` 强制**同步完成渲染**，但 `setX` 本身仍是同步入队 |

```tsx
const [count, setCount] = useState(0);

const handleClick = () => {
  console.log('1. 调用前:', count); // 0
  setCount(1);                    // ✅ 同步入队
  console.log('2. 调用后立即读:', count); // 0（闭包快照！）
  setCount(2);                    // ✅ 同步入队（与上一条合并）
  console.log('3. 再次读:', count);    // 0
};

useEffect(() => {
  console.log('4. useEffect 中:', count); // 2（批处理后最终值）
}, [count]);
```

💡 获取新 state 的正确姿势

| 场景                 | 方案              | 代码示例                                           |
| :------------------- | :---------------- | :------------------------------------------------- |
| **更新后执行副作用** | `useEffect`       | `useEffect(() => { /* 操作新 state */ }, [count])` |
| **依赖前一状态计算** | 函数式更新        | `setCount(prev => prev + 1)`                       |
| **需要同步读取 DOM** | `flushSync` + ref | 见上文示例                                         |
| **调试当前渲染值**   | 直接使用变量      | `console.log('本次渲染 count:', count)`            |

✅ 终极总结

1. **`setX` 本身是同步操作**：立即入队，无延迟
2. **“异步感”来源**：
   - 函数组件闭包特性 → 当前作用域 `x` 不变
   - React 调度器异步触发重新渲染
3. **React 18+ 核心改进**：
   - 所有上下文自动批处理 → 多次 `setX` 仅 1 次渲染
   - 无需手动 `unstable_batchedUpdates`
4. **开发建议**：
   - ✅ 用函数式更新解决闭包陷阱
   - ✅ 用 `useEffect` 响应 state 变化
   - ✅ 保留 StrictMode（双重渲染是保护机制）
   - ❌ 不要试图“等待” state 更新（违背 React 哲学）

#### 函数更新和优化

useState 自带了性能优化的机制：

- 每一次修改状态值的时候，会拿最新要修改的值和之前的状态值做比较（基于object.is 作比较）

- 如果发现两次的值是一样的，则不会修改状态，也不会通知视图更新（可以理解为，类似于PureComponent，在shouldComponentUpdate 中做了浅比较和优化）

- usetState 方法中，也可以在该方法中包含写一个函数，
  
   ```tsx
   let [state,setState]=useState(()=>{
       return total;
   })
   ```
  
  该函数只在第一次初始化的时候执行，之后的操作中不再执行该方法
  
- 如下所示，实际拿到的数据是 11，视图更新1次 （显示如： ②视图更新渲染）（每执行handle 方法视图渲染两次） 那如何实现累计呢，setXxx 方法中，需要将函数中的prev 进行累计返回即可： setX(prev=>{})

  -  第一次flushSync,setX(10+1)=11 通知视图渲染
  -  第二次flushSync,setX(10+1)=11，不通知视图渲染，闭包中 `x` 始终为初始值 10 → 每次都设为 11，但当前 state 已是 11 → React **Bailout**（`Object.is(11,11)=true`）

  ```tsx
  const [x, setX] = useState(10)
      console.log('视图更新渲染' +x)
      const handle = () => {
         for(let i=0;i<10;i++){
             flushSync(()=>{
                 setX(x+1)
             })
         }
      }
  ```

          ```tsx
              console.log('视图更新渲染' )
              const handle = () => {
                 for(let i=0;i<10;i++){
                     flushSync(()=>{
                         setX(prex =>{
                             return prex+1
                         })
                     })
                 }
          
              }
          ```



`useState` 的处理机制依赖于 React 的 Fiber 架构和 Hooks 链表。每次 `setState` 会触发更新调度，经过协调和提交阶段最终更新 UI。理解**批处理**、闭包陷阱和**函数式更新**有助于避免常见错误，写出更高效的 React 组件。

如果需要更深入的源码分析，可以查阅 React 源码中 `ReactFiberHooks.js` 的相关实现

###   useReducer 实现对状态统一管理✅

> useReducer 是useState 的升级，而sueState 是 state 的升级
>
> 使用 `useReducer` **结合 Context API** 可实现轻量级、类型安全的跨组件状态统一管理（“简易 Redux 模式”）。简单的说，就是useReducer 将 状态管理和 执行的函数剥离出来由客户端自己维护

```tsx
const [state, dispatch] = useReducer(reducer, initialArg, init?);
```

- **`reducer`**：纯函数 `(state, action) => newState`，根据当前状态和 action 返回新状态。
- **`initialArg`**：初始状态的值，或者传递给 `init` 函数的参数。
- **`init`**（可选）：惰性初始化函数 `(initialArg) => initialState`，返回真正的初始状态。如果提供，则 `initialArg` 会传入 `init`。
- **返回值**：`[state, dispatch]`，`state` 是当前状态，`dispatch` 用于触发状态更新。

> 💡 核心认知
> useReducer 的本质是：将状态更新逻辑从组件中剥离，交由纯函数（reducer）集中管理，并通过 React 的调度系统实现高效、可预测的状态流转。
> 它不是“异步更新”，而是 “同步入队 + 异步调度 + 批量处理” 的精密协作。理解其与 Fiber 架构、Concurrent Rendering 的关联，是掌握现代 React 状态管理的关键。

#### 内部工作机制（基于 Fiber 架构）

`useReducer` 与 `useState` 共享同一套底层机制：它们都存储在 **Fiber 节点** 的 `memoizedState` 属性所指向的 **Hooks 链表** 中。

每个 Hook 在链表中的结构大致如下（简化）：

```tsx
type Hook = {
  memoizedState: any;      // 当前状态值
  baseState: any;          // 基础状态（用于计算更新）
  baseQueue: Update<any> | null; // 待处理的更新队列
  queue: UpdateQueue<any> | null; // 更新队列（包含 pending 环形链表）
  next: Hook | null;       // 指向下一个 Hook
};
```

对于 `useReducer`，`queue` 存储的是该 Hook 专属的更新队列，其中包含：

- `pending`：指向一个环形链表，每个节点代表一次 `dispatch` 触发的更新（包含 action 和优先级等信息）。
- `dispatch`：绑定到当前 Fiber 和 Hook 的分发函数。

#### 更新流程

当调用 dispatch(action) 时，会执行以下步骤：
1. 创建更新对象：将 action 包装成一个更新节点（Update），并附加当前渲染的优先级信息。
2. 入队：将该更新节点加入对应 Hook 的更新队列（queue.pending 环形链表）。
3. 调度更新：标记该 Fiber 节点需要更新，请求调度（Scheduler）。
4. 重新渲染：React 在合适时机（如浏览器空闲）进入渲染阶段，从根节点开始协调。当执行到该函数组件时，会：
◦ 遍历更新队列，依次将每个 action 传入 reducer，计算出新的状态。
◦ 将计算后的新状态存入 memoizedState。
◦ 如果使用了 init 进行惰性初始化，首次渲染时会调用 init(initialArg) 得到初始状态。
5. 渲染组件：用新状态调用函数组件，生成新的 React 元素树。
6. 提交阶段：将变化应用到真实 DOM。
关键点：
• 多次 dispatch 在同一个事件循环中会被合并（批处理），只触发一次渲染。
• dispatch 函数本身是稳定的，不会在渲染间改变（除非组件被销毁重建）。

#### 与 useState 的关系

`useState` 实际上是 `useReducer` 的一个特例，其内部实现可以看作：

````tsx
function useState(initialState) {
  return useReducer(
    (state, action) => typeof action === 'function' ? action(state) : action,
    initialState
  );
}
````

- `useState` 的 `setState` 传入函数时，相当于 `dispatch` 了一个函数 action；传入非函数时，相当于直接替换状态。
- `useReducer` 则更通用，允许自定义 action 类型和更新逻辑。

#### 惰性初始化

useReducer 接受可选的第三个参数 init，用于延迟创建初始状态。这有助于将初始化逻辑提取出来，且只在首次渲染时执行：

```tsx
function init(initialCount) {
  return { count: initialCount };
}
const [state, dispatch] = useReducer(reducer, initialCount, init);
```

如果未提供 `init`，则 `initialArg` 直接作为初始状态；若 `initialArg` 是函数，在 `useState` 中会被调用，但在 `useReducer` 中**不会**（除非通过 `init`）

与 `useState` 相同，`useReducer` 的 `dispatch` 在 React 18+ 中默认自动批处理（包括异步回调）。如果需要立即更新，可以使用 `flushSync`：

#### 性能优化与注意事项

- **reducer 必须是纯函数**：不应有副作用，每次输入相同应返回相同输出。
- **状态不可变性**：reducer 中必须返回新对象，而不是修改原状态。
- **避免在 reducer 中执行异步操作**：所有副作用应放在事件处理或 `useEffect` 中。
- **dispatch 的稳定性**：`dispatch` 在组件的生命周期内保持不变，因此可以安全地传递给子组件，不会导致不必要的重渲染。
- **与 Context 结合**：常与 `useContext` 配合实现跨组件状态共享，将 `dispatch` 通过 context 传递下去，子组件可以直接触发更新。

#### 总结

`useReducer` 是 React 提供的强大状态管理工具，其内部利用 Fiber 上的 Hook 链表和更新队列来管理状态变更。它通过 `dispatch` 触发 action，经 reducer 计算新状态，最终驱动组件重新渲染。理解其机制有助于编写更可预测、更高效的 React 组件，尤其是在处理复杂状态时。

如果需要深入研究，可以查阅 React 源码中 `ReactFiberHooks.js` 中 `useReducer` 的实现，重点关注 `mountReducer` 和 `updateReducer` 两个阶段。

````jsx
import React,{useReducer,useState} from 'react'

//组件的局部容器 store
const initialState={
    num: 0
};
// 状态的store 中 action 
const reducer =function reducer (state,action){
    state= {...state}
    switch(action.type){
            case:'plus':
              state.num++;
              break;
            case: 'minus':
               state.num--;
               break;
            default;
    }
    return state;
}

// action.dispatch 
const A1= function A1(){
   let {state,dispatch}=useReducer(reducer,initialState);
    return <div className="bax">
    <span >{state.num}</span>
    <br/>
        <button onClick={()=>{
               dispatch({
                   type: 'plus'
               }) 
            }}>增加</button>
         <button onClick={()=>{
               dispatch({
                   type: 'minus'
               }) 
            }}>减少</button>
    </div>
}

export default A1
````



### useReducer+useContext跨组件共享状态✅



> Reducers 可以让你整合组件的状态更新逻辑。Context 允许你将信息传递给更底层的其他组件。你可以将 Reducers 和 Context 结合使用，来管理复杂屏幕的状态,每种方式都有其适用场景和底层机制,这种模式常被称为“轻量级 Redux”，适用于中小型应用
>
> - **核心哲学**: 状态应尽可能靠近使用它的组件。仅当必要时，才提升或全局化。
>
>   ​                                                                                                        — React 官方设计原则

核心思想

- **`useReducer`**：管理复杂的状态逻辑，通过 `dispatch` 触发更新，保证状态变化的可预测性。
- **`useContext`**：创建全局的上下文对象，让深层组件无需 props 就能直接访问共享数据。

两者结合后，我们可以在顶层组件中通过 `useReducer` 创建状态和 `dispatch` 函数，然后通过 `Context.Provider` 向下传递，任何子组件都能消费这些值并触发更新。

最佳思路实践：

- 一个父组件 `App`，负责管理状态。
- 两个子组件：`CounterDisplay` 显示当前计数，`CounterButtons` 提供增减按钮。
- 状态和 `dispatch` 分别通过不同的 Context 传递，以避免不必要的重渲染。

1. 创建 Context 文件（通常单独定义）

   ```tsx
   // store.js
   import React from 'react';
   
   // 分别创建 State 和 Dispatch 的 Context
   export const CountStateContext = React.createContext();
   export const CountDispatchContext = React.createContext();
   ```

2. #### 定义 Reducer 和初始状态

   ```tsx
   // reducer.js
   export const initialState = { count: 0 };
   
   export function countReducer(state, action) {
     switch (action.type) {
       case 'increment':
         return { count: state.count + 1 };
       case 'decrement':
         return { count: state.count - 1 };
       default:
         throw new Error(`Unhandled action type: ${action.type}`);
     }
   }
   ```

3. #### 在顶层组件中使用 Provider 提供状态和 dispatch

   ```tsx
   // App.js
   import React, { useReducer } from 'react';
   import { CountStateContext, CountDispatchContext } from './store';
   import { countReducer, initialState } from './reducer';
   import CounterDisplay from './CounterDisplay';
   import CounterButtons from './CounterButtons';
   
   function App() {
     const [state, dispatch] = useReducer(countReducer, initialState);
   
     return (
       <CountStateContext.Provider value={state}>
         <CountDispatchContext.Provider value={dispatch}>
           <div>
             <h1>跨组件状态共享示例</h1>
             				 	<CounterDisplay />
             <CounterButtons />
           </div>
         </CountDispatchContext.Provider>
       </CountStateContext.Provider>
     );
   }
   
   export default App;
   ```

   

4. #### 在子组件中通过 useContext 消费状态和 dispatch

   - ####     (**显示组件**：只读取状态，不触发更新。)

   ```tsx
   // CounterDisplay.js
   import React, { useContext } from 'react';
   
   import { CountStateContext } from './store';
   
   function CounterDisplay() {
     const state = useContext(CountStateContext);
     return <p>当前计数：{state.count}</p>;
   }
   
   export default CounterDisplay;
   ```

   -  （    **操作组件**：只获取 `dispatch` 函数，用于触发更新 ）

   ```tsx
   // CounterButtons.js
   import React, { useContext } from 'react';
   import { CountDispatchContext } from './store';
   
   function CounterButtons() {
     const dispatch = useContext(CountDispatchContext);
   
     return (
       <div>
         <button onClick={() => dispatch({ type: 'increment' })}>+1</button>
         <button onClick={() => dispatch({ type: 'decrement' })}>-1</button>
       </div>
     );
   }
   
   export default CounterButtons;
   ```

   ### 工作原理剖析

   1. **Context 的创建**：`React.createContext()` 生成两个独立 Context 对象，它们各自包含 `Provider` 和 `Consumer`。在底层，每个 Context 对象对应 Fiber 节点上的一个 context 依赖记录。
   2. **Provider 注入**：`App` 组件渲染时，通过 `CountStateContext.Provider` 和 `CountDispatchContext.Provider` 将 `state` 和 `dispatch` 注入到组件树中。这些值会存储在 Fiber 节点关联的 `context` 结构中。
   3. **消费机制**：
      - 当 `CounterDisplay` 调用 `useContext(CountStateContext)`，React 会向上查找最近的 `CountStateContext.Provider`，获取其 `value`（即当前 `state`）。
      - 同样，`CounterButtons` 通过 `useContext(CountDispatchContext)` 获取 `dispatch`。
   4. **更新流程**：
      - 点击按钮 → 调用 `dispatch({ type: 'increment' })`。
      - `useReducer` 内部将 action 加入更新队列，并调度重新渲染。
      - `App` 组件重新执行，`useReducer` 返回新的 `state`。
      - 由于 `state` 变化，`CountStateContext.Provider` 的 `value` 发生变化，React 会标记所有**消费了 `CountStateContext` 的组件**（即 `CounterDisplay`）为“需要更新”。
      - 这些组件随后重新渲染，获取最新的 `state.count`。
      - 注意：`CountDispatchContext.Provider` 的 `value`（即 `dispatch` 函数）在组件生命周期内**稳定不变**，因此消费它的组件（`CounterButtons`）不会因为状态变化而重新渲染。这就是我们将 `state` 和 `dispatch` 分开传递带来的性能优化。

#### 性能优化建议

- **拆分 Context**：如上述代码所示，将状态和 `dispatch` 放在不同的 Context 中，避免所有消费 `dispatch` 的组件因状态变化而重渲染（`dispatch` 本身不变）。

- **使用 `useMemo` 优化 value**：如果 Provider 的 value 是对象或数组，可以考虑用 `useMemo` 包裹，避免因父组件重渲染导致 value 引用变化，引发不必要的消费者重渲染。

  ```tsx
  const contextValue = useMemo(() => ({ state, dispatch }), [state, dispatch]);
  ```

  但由于我们已经拆分 Context，这一步不是必须的。

- **组件自身优化**：对于消费状态的组件，如果只依赖部分状态，可以使用 `React.memo` 配合自定义比较逻辑，或者将状态进一步拆分。







### Redux 工程化✅

> 官网： https://cn.redux.js.org/    + tsx 
>
> 在react 框架中，我们也有**公共状态管理的解决方案： 也就是公共管理容器**Redux 是一个可预测的状态容器，它通过单向数据流管理应用状态  
>
> - redux+react-redux、dva [redux-saga] 或者 umi、Mobx
>
> redux:  是JavaScript 引用的状态容器，将提供可预测的状态管理，除了react 一起使用外，还支持其他框

Readux 是一个小型的独立js 库、但是他通常与其他几个包一起使用：

- **React-readux**: 它让react 组件与redux 有了交互，可以从store 读取一些state,可以通过 dispatch actions 来更新store
- **Redux Toolkit**： 是我们推荐的编写redux 逻辑的方法，包含了我们认为i对于构建redux 应用程序不可少的包和函数，
- **Redux DevTools**  拓展： 可以显示redux 存储中的状态随时间变化的历史纪录，这允许您有效的调式应用程序





#### Redux 执行流程

1. **创建全局公共容器（store）legacy_createStore**，用来存储各组件需要的公共信息（该容器包含两部分：**公共状态/信息**以及**事件池**）, store 需要传入xxxreducer，需要创建对应的reducer(该reducer 中 存 状态)

   ```tsx
   const initialState = { count: 0 };
   
   function counterReducer(state = initialState, action) {
        // ...处理 action
     switch (action.type) {
       case 'INCREMENT':
         return { count: state.count + (action.payload || 1) };
       case 'DECREMENT':
         return { count: state.count - (action.payload || 1) };
       default:
         return state;
     }
   }
   const store =legacy_createStore(counterReducer)
   ```

2. **定义触发条件 的action 行为**

   ```tsx
   // actions.js
   export const increment = (amount = 1) => ({
     type: 'INCREMENT',
     payload: amount
   });
   
   export const decrement = (amount = 1) => ({
     type: 'DECREMENT',
     payload: amount
   });
   ```

3.  **使用store.dispatch(action)， 触发状态更新**

4. 使用 `store.subscribe(listener)` 注册监听函数，每次 dispatch 后都会执行

   ```tsx
   // 订阅，每次状态变化时打印最新状态
   const unsubscribe = store.subscribe(() => {
     console.log('当前 count:', store.getState().count);
   });
   
   // 再次分发，自动触发上面的回调
   store.dispatch(increment());  // 输出：当前 count: 4
   store.dispatch(decrement());  // 输出：当前 count: 3
   
   // 取消订阅
   unsubscribe();
   ```

   

   **与项目挂网方式（根文件）：**

   1. 调用React.createContext 创建一个ThemeCfontext 对象,并通过该对象调用Provider 作为一个标签 包裹需要传递的子组件共享该store 中的状态值或者行为方法

      ```tsx
      //ThemeContext.tsx
      import React from "react";
      
      const ThemeContext = React.createContext();
      export default  ThemeContext; 
      ```

      ```tsx
      import ThemeContext from './ThemeContext';
      
      const root = ReactDOM.createRoot(document.getElementById('root'));
      root.render(
          <ConfigProvider locale={zhCN}>
              <ThemeContext.Provider
                  value={{
                  store
                  }}>
                  <Vote/>
              </ThemeContext.Provider>
          </ConfigProvider>
      );
      ```

      -    类组件和函数组件从上下文中 获取最新状态

        - ​    函数组件：使用useContext(ThemeContext) 解构出store 对象，并通过store.getState() 解构出对应的状态变量, 并同时释放上一个行为

          ```tsx
          const {store} = useContext(ThemeContext);
               // 获取容器中的公共状态
          let {supNum, oppNum}= store.getState();
          
          useEffect(() => {
                  // let unsubscribe = store.subscribe(让组件更新方法)
                  //      + 将组件更新方法放在 STORE 的事件池中
                  //      + 返回的 unsubscribe 方法执行，可以把刚才放入事件池中的方法移除
                  let unsubscribe = store.subscribe(update);store.subscribe 的调用时机严格遵循“初始化绑定”原则：必须在 dispatch 任何业务 action 之前完成订阅，否则会丢失状态变更通知。
                  return （） =>{
                      unsubscribe(); // 在上一次组件释放的时候，把上一次放在事件池中的方法释放掉,
                  }
              }, [num]);
          ```

        - 类组件： 通过ThemeContext 对象解构 contextType,在render()方法中，通过this.context  解构出store ，然后在通过store.getState() 解构出 状态变量

          ```tsx
           static contextType = ThemeContext;
              render() {
                  const {store} = this.context;
                  let {supNum, oppNum} = store.getState();
                  return <div className="main">
                      <p>支持人数：{supNum}人</p> // 获取公共状态信息做绑定
                      <p>反对人数：{oppNum}人</p>
                  </div>;
          
              }
              componentDidMount() { // 类组件第一次渲染完毕，把 “让更新的办法”，基于store。subsoribe 放入到事件池中；类组件直接基于 forceUpdate 强制更新即可
                  const {store} = this.context;
                  store.subscribe(() => {
                      this.forceUpdate();
                  });
          ```

   2. 需要在项目的最外层，也即是根项目（main.tsx）中匹配值, 至此，该流程编程结束（后面就可以在其他子组件中使用共享状态值了）

      ```tsx
      import {Provider} from "react-redux";
      import store from "@/store";
      
      createRoot(document.getElementById('root')!).render(
        <Provider store={store}>
            <BrowserRouter>
                <App />
            </BrowserRouter>
      {/*StrictMode*/}
        </Provider>,
      )
      ```

      -   这种方式，子组件在使用它时一般调用  **useSelector**  Hook 函数，在函数组件中**高效、安全地从 Redux Store 中提取状态数据**。它会自动订阅 Store 变化，并在相关状态更新时触发组件重渲染 ，并能自动销毁

        ```tsx
        const { name, email, role } = useSelector(
            state => ({
              name: state.user.profile.name,
              email: state.user.profile.email,
              role: state.user.role
            }),
        ```

      - connect 也是同样的作用

   

   通过 const dispatch =useDispatch(), 出一个对象，并调用这个对象执行action

                  ```tsx
                   const dispatch = useDispatch();
                      const changNum = () => {
                          dispatch({
                              type: "add"
                          })
                      }
                  ```

   :  ts 中提供了ReturnType ，用来获取函数类型的返回值,一般建议创建一个type.d.ts  放在这里

   ```tsx
   type RootState = ReturnType<typeof store.getState>
   ```

   :  同时，我们也可以声明一个全局 的支持ts scss 等文件的global.d.ts 

   ```ts
   // 支持 CSS Modules（.module.scss）
   declare module '*.module.scss' {
       const classes: { readonly [key: string]: string };
   
       export default classes;
   }
   
   // 可选：支持全局 SCSS（非 Modules，如 reset.scss）
   declare module '*.scss' {
       const content: Record<string, string>;
   
       export default content;
   }
   
   declare  module  '*.ts';
   ```

   

#### Redux 的基础操作和思想

```json
下载相关依赖：
  - @reduxjs/toolkit
  - redux
  - redux-logger
  - redux-promise
  - redux-thunk
  - react-redux
```

##### 创建store 公共容器

1.  创建一个store 全局公共容器，用来存储各组件需要的公共信息。

      **一般在src 目录下创建store 包下创建下index.js 存储**、可以把它理解为一个状态改变的控制器      

    ```js
    import {createStore} from 'redux'  
    /*管理员： 修改stroe 容器的公共状态*/
    let initial{
        supNum: 10,
        oppNum: 5
    }
    const reducer = function reducer(state=initial,action){
    // state: 存储store 容器种的公共状态（最开始美誉偶的时候，赋值初始状态值Initial）
    // action: 每一次基于dispatch 派发的时候，传递进来的行为对象（要求必须具备type 属性，存储派发的行为标识）
    // 接下来我们需要基于派发的行为标识，修改store 容器中的公共状态信息(要等到最后return的时候，我们需要先克隆)
      state=_.clone(true,state) 或者 state = {...state} // 浅克隆， 最开始，我们应该把获取的state 状态克隆一份，只是对第一级克隆，第二季无法克隆
    // 接下来我们需要基于派发的行为标识，修改store 容器中的公共状态信息
        swithc (action.type){
            case 'VOTE_SUP':
              state.supNum++;
              break;
            case 'VOTE_OPP':
              state.oppNum++;
              break;
            default:   
        }
    
        //return 的内容，会整体替换store容器中的内容
        return state;
    };
    
    /*创建store 公共容器*/ 
    const store=createStore(reducer);
    export default store;
    
    ```

    - 第一次派发，state 没有值，会把initial 的值赋值给state
      - 第一次派发是在redux 内部派发的 （目的： 给state 赋值初始值）； 第一次派发，传递的action.type 不会和任何的逻辑匹配 
      - 第二次派发 对业务逻辑进行匹配；第一次dispatch 派发，都会把reducer 执行   

##### 将store 容器设置为上下文共享

> - 在index.jsx 中，基于ThemeContext.Provider 把创建的store 放在上下文中
> - 因为所有的组件最后都是在index.jsx中渲染，所有的组件都可以理解为 index.jsx 的后代组件，基于上下文方案，获取在上下文存储的store就可以了

创建上下文对象： ThemeContext.js

```js
//ThemeContext.tsx
import React from "react";

const ThemeContext = React.createContext();
export default  ThemeContext; 
```

index.jsx

```jsx
import ThemeContext from './ThemeContext';

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
    <ConfigProvider locale={zhCN}>
        <ThemeContext.Provider
            value={{
            store
            }}>
            <Vote/>
        </ThemeContext.Provider>
    </ConfigProvider>
);
```

##### 子组件使用上下文

- 函数组件中，通知组件更新必须要构建状态值的变化  
- 类组件中，通知组件更新直接使用强制方法 this.forceUpdate();

```jsx
import React, {useContext, useState, useEffect} from "react";
import './Vote.less';
import VoteMain from './VoteMain';
import VoteFooter from './VoteFooter';
import ThemeContext from "../ThemeContext";// 上下文对象

const Vote = function Vote() {

  const {store} = useContext(ThemeContext);
     // 获取容器中的公共状态
    let {supNum, oppNum}= store.getState();
    // 组件第一次渲染完成后，将组件更新方法放在 STORE 的事件池中
    let [num, setNum] = useState(0);
    const update = () => {
        setNum(num + 1);
    };
    useEffect(() => {
        // let unsubscribe = store.subscribe(让组件更新方法)
        //      + 将组件更新方法放在 STORE 的事件池中
        //      + 返回的 unsubscribe 方法执行，可以把刚才放入事件池中的方法移除
        let unsubscribe = store.subscribe(update);store.subscribe 的调用时机严格遵循“初始化绑定”原则：必须在 dispatch 任何业务 action 之前完成订阅，否则会丢失状态变更通知。
        return （） =>{
            unsubscribe(); // 在上一次组件释放的时候，把上一次放在事件池中的方法释放掉,
        }
    }, [num]);
   return(
       <div className="vote-box">
           < div className="header">
               < h2 className="title"> React是一个很棒的前端框架 < /h2>
               <span className="num">{supNum + oppNum}</span>
           </div>
           <VoteMain/>
           <VoteFooter/>
       </div>
   )
};

```

**类子组件使用上下文**

```jsx
import React from "react";
import ThemeContext from "../ThemeContext";

class VoteMain extends React.Component {

    static contextType = ThemeContext;
    render() {
        const {store} = this.context;
        let {supNum, oppNum} = store.getState();
        return <div className="main">
            <p>支持人数：{supNum}人</p> // 获取公共状态信息做绑定
            <p>反对人数：{oppNum}人</p>
        </div>;

    }
    componentDidMount() { // 类组件第一次渲染完毕，把 “让更新的办法”，基于store。subsoribe 放入到事件池中；类组件直接基于 forceUpdate 强制更新即可
        const {store} = this.context;
        store.subscribe(() => {
            this.forceUpdate();
        });
}
export  default  VoteMain;
```

**action 派发**

```jsx
import React, {useContext} from "react";
import {Button} from 'antd';

import ThemeContext from "../ThemeContext";

const VoteFooter = function VoteFooter() {
    const {store} = useContext(ThemeContext);
    return <div className="footer">
        <Button type="primary"
                onClick={() => {
                    store.dispatch({
                        type: 'VOTE_SUP'
                    });
                }}>
            支持
        </Button>  
    </div>;
};
export default VoteFooter;
```

#### 模块化 Redux 思想

##### 抽取Reduce

1.  Xxreducer.tsx 中 的结构： 

   - 初始化状态  和   状态的变化控制器

     ```tsx
     const defaultState = {
         num: 20   // 可抽取
     }
     ```

     ```tsx
     const Areducer = function Areducer(state = defaultState, action:{type:string}) {
         const newState = JSON.parse(JSON.stringify(state))
         switch(action.type){
             case "add":
                 newState.num++ //  可抽取部分
                 break;
             default:
                 break;
         }   
         return newState;
     }
     export default Areducer
     ```

2. 这个优化可以将该reducer结构中(初始化状态、状态的变化控制器) 抽取出来（采用json 格式化（从内而外模块化））:  这里优化到主要新加入方法就能自动生成对应的action

```tsx
 const store= {
    state: {
        num: 20
    },
    actions: {
        add(newState: { num: number }, action: { type: string }) {
            newState.num++
        }
    },
    actionNames: {
    }

}
let actionNames={}
 for(let key in store.actions){
     actionNames[key]=key
 }
 store.actionNames=actionNames
 export default store;

```

那么，状态的变化控制器优化如下等同 switch case 语句

```tsx
   for(let key in handlNum.actionNames){
        if(action.type === handlNum.actionNames[key]){
           handlNum.actions[handlNum.actionNames[key]](newState,action);
           break;
        }
    }
```

##### 合并多个reducer

```js
reduer.js
import {combineReducers} from 'redux';
import voteReducer form './voteReducer';
import personlReducer from './personalReducer';

const reducer = combineReducers({
    vote: voteReducer,
    personal: personlReducer
});
export default reducer;
```



##### 派发行为标识宏管理

> redux工程化的第二步：
>
> - 第一次dispatch 派发的时候，都会去每个模块的reducer 中找一遍，把所有和派发行为标识匹配的逻辑执行
>   -  可能存在，团队协做的时候，可能存在 派发的行为标识存在冲突； 所以我们要求派发的行为标识必须是唯一的  
>   -  基于宏管理（统一管理）： 让所有需要派发的行为标识，唯一性



store /**action-types**.js  ： **统一管理需要派发的行为标识：**

```js
/*
统一管理需要派发的行为标识：
  + 为了保证不冲突，我们一般都是这样命名： 模块名——派发的行为标识（大写）
  + 变量和存储的值是一致的
  + 所有需要派发的行为标识，都在这里定义
*/
export const VOTE_SUP = "VOTE_SUP";
export const VOTE_OPP = "VOTE_OPP";
```

##### actionCreator 的创建

> 合并多个action 就叫做 actionCreator

```js
/*
vote 板块要派发的行为对象管理
  voteAction 包含很多方法，每一个方法返回都会返回派发的行为对象

*/
import * as  TYPES from '../action-types';
const voteACtion ={
    support (){
        return {
            type: TYPES.VOTE_SUP
        }   
    },
    ......
}
    。。。。。。。。 很多个xxxAction.tsx 
```

合并多个xxXAction.js

```jsx
/*
导入多个xxxAction.js 对象，合并为一个action 即可
*/
import voteAction from './voteAction';
import personalAction from './personalAction'；

const action ={
    vote:voteAction,
    personal: personalAction;
}
export default action

```

如何整合action

```jsx
import React, {useContext} from "react";
import {Button} from 'antd';
/*
导入action 对象
**/
import action from './action';
import ThemeContext from "../ThemeContext";

const VoteFooter = function VoteFooter() {
    const {store} = useContext(ThemeContext);
    return <div className="footer">

        <Button type="primary"
                onClick={() => {
                    store.dispatch({
                       action.vote.support（）； // 整改后
                    });
                }}>
            支持
        </Button>
    </div>;
};
export default VoteFooter;
```



#### React-redux 的基础应用

> connect (**mapStateToProps**, **mapDispatchToProps**)(需要渲染的组件
>
> 1. **mapStateToProps**：可以获取到 Redux 中的公共状态，将需要的信息作为属性传递到组件
>
>    ```tsx
>    connect(state=>{
>       // state：存储 Redux 容器中所有模块的公共状态信息 返回对象中的信息，即要作为属性传递到组件
>    return {
>        supNum:state.vote.supNum,
>        info:state.personal.info
>    })(Vote);
>    ```
>
> 2. **mapDispatchToProps**：将需要派发的任务作为属性传递组件
>
>    ```tsx
>    connect(
>        null,
>        dispatch => {
>            return {
>                ...返回对象中的信息，将作为属性传递组件
>            };
>     })(Vote);
>    ```
>
>    

1.  react-redux 中导入 Provider 实现全局注入store,并在该标签中传入store 属性值即可，就不需要自己创建上下文对象了

    ```tsx
    index.tsx
    ReactDOM.render(
        <ConfigProvide>
      <Provider store={store}> {/* 关键：使所有子组件可访问 store(共享状态配置) */}
        <App />
      </Provider>
        </ConfigProvide>
      document.getElementById('root')
    );
    ```

    -   **对于函数组件来讲**：

      ```tsx
      import {connect} from 'react-redux'
      
      const Vote = function Vote (props) {
      let { supNum, oppNum } = props;
      return <div className="vote-box">
            <span className="num">{supNum + oppNum}</span>
      };
              
      export default connect(state => state.vote) (Vote);
      
      /* 包含等价于：
      export default connect(state => {
      return {
          supNum: state.vote.supNum, 合并reducer后形成的容器中的公共状态
          /*
          state={
          vote:{
               supNum: 10
             }
          }
      */
      }) (Vote); */
      ```

    - 对于类组件来讲

      ```tsx
      import {connect} from 'react-redux';
      class VoteMain extends React.Component {
          render() {
              let {supNum, oppNum} = this.props;
              return <div className="main">
                  <p>支持人数：{supNum}人</p>
                  <p>反对人数：{oppNum}人</p>
              </div>;
          }
      }
      export default connect(state => state.vote)(VoteMain); 
      ```

2.  Action 派发任务

    ```tsx
    import {connect} from 'react-redux'
    
    const VoteFooter = function VoteFooter(props) {
        let {support, oppose} = props;
        return <div className="footer">
            <Button type="primary" onClick={support}>支持</Button>
            <Button type="primary" danger onClick={oppose}>反对</Button>
        </div>;
    };
    export default connect(
        null,
        action.vote // 这里的返回类型是 type: "cace"：
    )(VoteFooter);
    ```



##### redux和react-redux 的归纳梳

🌰 **一句话流程**：
`Provider` 注入 store → 组件用 `useSelector` 读状态 / `useDispatch` 派发动作 → 用户操作触发 action → reducer 生成新 state → 订阅组件自动更新 UI ,**react-redux ```就是帮助我们简化redux 在组件中的使用```**

1.  把reducer/状态按照模块进行划分和管理；把所有模块的reducer 合并为一个即可！！!
2.  每一个任务派发，都会把所有模块的reducer,依次执行，派发时候传递的行为对象（行为标识）是统一的！！！所以我们要保证； 各个 模块之间，派发的行为标识的唯一性 ===> 派发行为标识的统一管理
3.  创建action/ actionCreator 对象，也是按照模块管理我们需要开发的行为对象: https://raw.githubusercontent.com/Hashmite/PicGo/main/img/20260125160112247.png



以上，就是我们的redux



#### redux 中间件及处理机制

> - redux-logger : 每一次派发，在控制台输出派发日志，方便对redux  操作进行调试， 输出的内容： 派发之前的状态，派发的行为以及派发后的状态
> - redux-thunk / redux-promise： 实现异步派发（每一次派发的时候，需要传递给reducer 的action 对象中的内容，是需要异步获取的）
> - redux-saga https://raw.githubusercontent.com/Hashmite/PicGo/main/img/20260131091710176.png

##### 使用redux 中间件

- 中间件日志

```jsx
import {createStore, applyMiddleware} from 'redux';
import reducer from './reducers';
import reduxLogger，reduxThunk from 'redux-logger';

const store = createStore(
     reducer,
    applyMiddleware(reduxLogger,reduxThunk)  // 引入中间件：applyMiddleware ，并加redux 日志加载其中
);

export default store;
```



- 中间件异步派发： 实际开发中是需要异步操作  ，例如： 在派发的时候，我们需要先向服务器发送请求，把数据拿到后，再进行派发，此时需要中间件 redcuxThunk
  - await关键字必须写在被async修饰的函数中,但是他会阻塞进程,await是等待的意思，那么它等待什么呢，它后面跟着什么呢？其实它后面可以放任何表达式，**不过我们更多的是放一个返回promise 对象的表达式**。注意await 关键字只能放到async 函数里面，比如执行一个方法立刻返回结果
  - 在不使用任何中间件的情况下，**actionCreator 对象中，是不支持异步操作的；**我们要保证方法执行，要必须立刻返回标准的action 对象，

```jsx
const delay =(interal =100)=>{
    return new Promise(resolve =>{
        setTimeout(()=>{
            resolve();
        },interval);
    })
}
## 一个函数中如果加了async 和await ，拿到的这个对象是promise 实例，且状态是pendings，当 awati delay() 没有立马拿到的结果，而是返回一个promise 实例，则会抛出异常
let fn = async()=>{
    await delay();
    return {x:100};
}
fn().then(value =>{
    console.log(value);
})
```

##### redux-thunk 异步

```jsx
//  错误的使用方式
const voteAction ={
    async support(){
        await delay();
        return {
            type: TYPES.VOTE.SUP
        }
    }
}

// 正确的使用方式, redux-thunk  中间件语法, 其实就是返回一个函数
const voteAction ={
    support(){
       return async (dispatch) =>{
        await delay();
        return {
            type: TYPES.VOTE.SUP
        };
       }
       
   }
}

```



其实真正的源码是这样的处理； redux-thunk 中间件会重写dispatch 方法，第一次点击按钮，用到的dispatch 其实是重写 这个dispatch,传递给dispatch 的是一个函数(没有type),此时即不会报错，也不会通知reducer，仅仅只是返回这个函数执行

```jsx
//redux-promise 中间件
const voteAction ={
    
// redux-promise 中间件， 
    async support(){
        await delay();
        return {
            type: TYPES.VOTE.SUP
        }
    }
}
}

那么在 store 中 ，就要这样配置
import {createStore, applyMiddleware} from 'redux';
import reducer from './reducers';
import reduxLogger from 'redux-logger';
import reduxThunk from 'redux-thunk';
import reduxPromise from 'redux-promise';

const store = createStore(
     reducer,
    applyMiddleware(reduxLogger,reduxThunk,reduxPromise)  // 引入中间件：applyMiddleware ，并加redux 日志加载其中
);

export default store;



============================================================================================================
    第一次点击返回按钮
     dispatch (voteAciton.oppose())
1. 此dispatch也是被重写的，传递进来的是promise 实例；
  + 没有type 属性，但是不报错
  + 也不会通知reducer 执行
2. 但是他会监听voteAction.oppose 执行的返回值（promise实例）,等待实例为成功的时候，他内部会自定在派发一次任务
  + 用到的是 store.disapthc 派发（会通知reducer 执行了）
  + 把实例为成功会的结果（也即是我们安徽的标准action 独享） 传递给reducer，实现状态更新
    
```



redux-promise 和 redux-thunk 中间件，都是处理异步派发的，它们相同的地方

1. 都是两次派发

   - 第一次派发是重写后的dispatch；这个方法不会去校验对象是否有 type 属性；也不会在传递对象时校验对象是否为标准普通对象！


   - 这次派发，仅仅是为了第二次派发
     - redux-thunk：执行返回的函数，执行真正的 dispatch 传递函数、
     - redux-promise：监听返回的 promise 实例，在实例为成功后，需要基于

真正的 dispatch，执行成功的结果，再进行派发！！！

2.  区别

    reduc-thunk 的第二次派发是手动处理的

    redux-promise 是自动处理的





Qwen3-Max-Thinking



思考已完成 （用时23秒）



#### 🚀 redux-toolkit 的应用（终结解决方案）

> Redux Toolkit 是 **官方推荐的 Redux 标准写法**，彻底解决你之前遇到的所有问题（中间件配置、Action 格式、Vite 兼容性等）, redux toolkit 最大的特点
>
> - 基于切片机制，把reducer 和 actionCreator 混合在一起了
> - yarn add @reduxjs/toolkit react-redux

##### 1. `configureStore` - 创建 store

> 替代传统的 `createStore`，自动帮我们组合 reducer、添加中间件（默认包含 redux-thunk）并启用 Redux DevTools

```tsx
import { configureStore } from '@reduxjs/toolkit'
import counterReducer from './counterSlice'

const store = configureStore({
  reducer: {
    counter: counterReducer,
    // 可以放入多个 slice reducer
  },
})
```

##### 2. `createSlice` - 定义状态切片

> 接收一个包含名称、初始状态、reducer 函数的对象，自动生成对应的 action creators 和 action types。

```tsx
import { createSlice } from '@reduxjs/toolkit'

const counterSlice = createSlice({
  name: 'counter',
  initialState: { value: 0 },
  reducers: {
    increment: (state) => {
      state.value += 1   // 直接“修改” state（Immer 会处理不可变更新）
    },
    decrement: (state) => {
      state.value -= 1
    },
    incrementByAmount: (state, action) => {
      state.value += action.payload
    },
  },
})

// 导出生成的 action creators
export const { increment, decrement, incrementByAmount } = counterSlice.actions
// 导出 reducer，用于配置 store
export default counterSlice.reducer
```

##### 3. `createAsyncThunk` - 处理异步逻辑

> 创建一个异步 thunk，它会自动派发 pending / fulfilled / rejected 三种状态的 action。

```tsx
import { createAsyncThunk, createSlice } from '@reduxjs/toolkit'
import { fetchUserById } from './api'

// 异步 thunk
export const fetchUser = createAsyncThunk('users/fetchById', async (userId) => {
  const response = await fetchUserById(userId)
  return response.data
})

const usersSlice = createSlice({
  name: 'users',
  initialState: { entities: [], loading: 'idle' },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchUser.pending, (state) => {
        state.loading = 'loading'
      })
      .addCase(fetchUser.fulfilled, (state, action) => {
        state.loading = 'idle'
        state.entities.push(action.payload)
      })
      .addCase(fetchUser.rejected, (state) => {
        state.loading = 'idle'
        // 可处理错误
      })
  },
})
```

##### 读取和修改状态

> 使用 `useSelector` 获取数据，`useDispatch` 派发 action。

```tsx
import React from 'react'
import { useSelector, useDispatch } from 'react-redux'
import { increment, decrement, incrementByAmount } from './counterSlice'

export function Counter() {
  const count = useSelector((state) => state.counter.value)
  const dispatch = useDispatch()

  return (
    <div>
      <button onClick={() => dispatch(increment())}>+</button>
      <span>{count}</span>
      <button onClick={() => dispatch(decrement())}>-</button>
      <button onClick={() => dispatch(incrementByAmount(5))}>+5</button>
    </div>
  )
}
```









## React 生命周期

> **React 组件生命周期是指组件从创建、渲染、更新到卸载的整个过程**。在 React 的不同版本中，生命周期 API 有所变化，但核心概念一致。下面分**类组件**和**函数组件**两部分介绍。

### 类组件生命周期

#### React 16.3 之前（旧版）

- **挂载阶段**
  - `constructor(props)`：初始化 state、绑定方法。
  - `componentWillMount()`（已废弃）：在渲染前调用，服务端渲染会调用。
  - `render()`：必须，返回 JSX。
  - `componentDidMount()`：组件挂载后调用（DOM 已存在），适合做数据请求、订阅、操作 DOM。

- **更新阶段**（由 props 或 state 变化触发）
  - `componentWillReceiveProps(nextProps)`（已废弃）：当 props 改变时调用，用于根据新 props 更新 state。
  - `shouldComponentUpdate(nextProps, nextState)`：返回布尔值决定是否重新渲染，可用于性能优化。
  - `componentWillUpdate(nextProps, nextState)`（已废弃）：渲染前调用，不能在此调用 `setState`。
  - `render()`：重新渲染。
  - `componentDidUpdate(prevProps, prevState)`：更新后调用，可操作 DOM 或发起网络请求。

- **卸载阶段**
  - `componentWillUnmount()`：组件卸载前调用，用于清除定时器、取消订阅等清理工作。
- **错误处理**
  - `componentDidCatch(error, info)`：捕获子组件错误，实现错误边界。

####  React16.3+废弃部分生命周期,引入新方法

React 16.3 废弃了 `componentWillMount`、`componentWillReceiveProps`、`componentWillUpdate`，并引入了两个静态方法：

- **`static getDerivedStateFromProps(props, state)`**
  在 render 前调用（挂载和更新时都会），返回对象更新 state 或返回 null。用于根据 props 派生 state。
- **`getSnapshotBeforeUpdate(prevProps, prevState)`**
  在最近一次渲染输出（提交到 DOM 之前）调用，返回值作为 `componentDidUpdate` 的第三个参数，用于捕获 DOM 信息（如滚动位置）。

新版生命周期顺序：

- **挂载**
  `constructor` → `getDerivedStateFromProps` → `render` → `componentDidMount`
- **更新**
  `getDerivedStateFromProps` → `shouldComponentUpdate` → `render` → `getSnapshotBeforeUpdate` → `componentDidUpdate`
- **卸载**
  `componentWillUnmount`

## useEffect

> `useEffect` 是最常用的副作用 Hook，可以模拟挂载、更新和卸载。它让函数组件能够执行在渲染过程之外的操作 ,**可以看作是[componentDidMount]、`componentDidUpdate`和[componentWillUnmount]这三个类组件生命周期方法的组合**，通过控制第二个**依赖数组参数**来决定执行时机

作用：

1. **触发数据请求**
2. **清理副作用**
3. 将请求逻辑放在 `useEffect` 中，遵循 React 函数组件的标准模式：渲染 → 副作用 → 更新状态 → 重新渲染

- **空依赖 `[]`** → 仅挂载/卸载时执行（模拟 componentDidMount /  componentWillUnmount）
- **无依赖** → 每次渲染后执行（慎用！易导致性能问题）
- **依赖变化** → 精确控制更新时机  模拟 `componentDidUpdate`

- useEffect(callback，[]): （设置了空数组）但没设置依赖 , **模拟 `componentDidMount`** 

  ```tsx
  useEffect(() => {
    return () => {
      // 清理（模拟 componentWillUnmount）
    };
  }, []);
  ```
  
  - 第二个参数传空数组 `[]`，副作用只会在首次渲染后执行一次
  
  - **只有第一次渲染完成后，才会执行callback** ，等价于 componentDidMount ，每一次视图更新完毕后，callback 不再执行
  - callback 中，获取的都是最新状态值
  
- useEffect(callback，[num]): (每次渲染后执行) 设置了依赖, 只有依赖变化才执行，**模拟 `componentDidUpdate`**

  ````tsx
  useEffect(() => {
    // 每次 count 变化后执行 callback
  }, [count]);
  ````

  - 数组当中还可以放多个状态值，**第一次渲染完毕后**，执行callback，
  - 当依赖的状态值，或多个状态值中 的一个发生改变，也会触发callback 执行，依赖的状态如果没有改变，组件更新的时候callback 不会执行
  - 如果 callback 返回了一个小函数，那么，该小函数会在第一次渲染完毕后把组件释放的时候把上一次返回的小函数执行

-  useEffect(callback，[num]): 在 `useEffect` 的返回函数中执行清理工作     模拟 `componentWillUnmount`

  ```tsx
  useEffect(() => {
    const subscription = props.source.subscribe();
    return () => {
      subscription.unsubscribe(); // 组件卸载时调用
    };
  }, [props.source]);
  ```
  
- ### `useLayoutEffect`

  与 `useEffect` 类似，但它在 DOM 变更后**同步**调用，适合读取布局或触发重绘（类似 `componentDidMount` 和 `componentDidUpdate` 的同步版本）



📊 Hooks 与类组件生命周期精准对照表

| 类组件生命周期            | 函数组件实现方式                         | 关键说明                   |
| :------------------------ | :--------------------------------------- | :------------------------- |
| `constructor`             | `useState(() => ...)`                    | 惰性初始化，避免重复计算   |
| `render`                  | **整个函数体**                           | 每次渲染重新执行（纯函数） |
| `componentDidMount`       | `useEffect(() => { ... }, [])`           | 依赖空数组，仅挂载后执行   |
| `componentDidUpdate`      | `useEffect(() => { ... }, [dep])`        | 依赖变化时执行（含首次）   |
| `componentWillUnmount`    | `useEffect(() => () => { cleanup }, [])` | 返回清理函数               |
| `shouldComponentUpdate`   | `React.memo(Comp, compare)`              | 浅比较 props，避免重渲染   |
| `getSnapshotBeforeUpdate` | `useLayoutEffect`                        | 读取 DOM 布局前状态        |
| `componentDidCatch`       | ❌ **必须用类组件**                       | 函数组件无法实现错误边界   |

## uselayoutEffect  和 useEffect 的细节

- useEffect 必须在函数的最外层上下文中调用，不能把其嵌入到条件判断、循环等操作语句中
- useEffect 如果设置了返回值，则返回值必须是一个函数（代表组件销毁时触发）；如果经过async 修饰，返回都是一个实例，而不是函数
  -  此时，我们可以使用 Xxx.then(箭头函数)，即可忽略掉返回一个实例的问题  或者，在内部包括一个小函数 并执行该小函数

如果链表中的callback 执行又修改了状态值（视图更新）

- 对于useEffect 来讲： 第一次真实DOM 已经渲染，组件更新会重新渲染真实的DOM
- 对于useLayoutEffect来讲，第一次真实DOM 还未渲染，遇到callback中修改了状态，视图立即更新，创建出来的虚拟DOM，然后和上一次的虚拟DOM 合并在一起渲染为真实DOM. 也就是此类场景下，真实DOM 只渲染一次，不会出现图像的闪烁
  -  useLayoutEffect 会阻塞浏览器渲染真实DOM（真实DOM 已经创建），优先执行Effect链表中的callback  

 useLayoutEffect 优先于useEffect  第一个首先输出更新

- useEffect: 浏览器肯定会把第一次的真实DOM 绘制了，再去渲染第二次真实DOM 
- useLayoutEffect: 浏览器是把两次真实DOM 的渲染，合并到一起渲染    

视图更新步骤

1. 第一步： 基于 bable-preset-react-app 把jsx编译为createElement 格式
2. 把reacteElement 执行，创建出虚拟DOM
3. 基于root,render 方法把虚拟DOM 变为真实DOM 对象（DOM-DIFF）
   1. useLayoutEffect 阻塞第四步操作，先去执行Effect 链表中的方法（同步操作）
   2. useEffect 第四步操作和Effect链表中的方法执行，是同时进行的（异步操作） 
4. 浏览器渲染和绘制真实DOM 对象

## uselmperativeHandle

类组件中，我们基于ref 可以做的事情 ：

1. 赋值给一个标签，获取DOM 元素
2. 赋值给一个类子组件： 获取子组件实例（可以基于实例调用子组件中的属性和方法等）
3. 赋值给一个函数子组件： 报错（需要配合React.forwardRef 首先ref 转发，获取子组件中的某一个 DOM 元素）

ref 的使用方式：

- ref=‘box’; this.refs.box 获取（不推荐使用）

- ref={x=>this.box=x}; this.box 获取

- this.box=React.createRef(); 创建一个ref 对象

  < ref={this.box}> this.box.current  获取DOM 元素

如何在函数中 使用ref 呢？

1. 基于 “ref={函数}” 的方式，可以把创建的DOM 元素（或者子组件的实例）赋值给box 变量
2. 也可以基于React.createRef() 创建一个ref 对象
3. 推荐使用useRef函数直接创建ref 对象，该方式也只能在函数组件中使用	 

​        let box=useRef(null)



- useRef ,  每一次在组件更新时，再一次执行该方法时，获取的还是第一次创建的对象（推荐使用）
- React.createRef(); 每一次在组件更新时，再一次执行该方法时，都会创建一个全新的ref 对象。比较狼垡资源

总结： 在类组件中，创建ref 对象，我们基于React.createRef 处理：但是在函数组件中，为了保证性能，我们应该使用专属的 useRef 处理



在父组件中调用子组件情况：

- 当调用的是函数子组件时： 需要将该函数组件放在React.forwardRef(函数组件名(props,ref)) 进行转发使用，父组件想要获取子组件中的某个元素可以直接在该属性上加入 ref={ref}

  -   **如果想获取子组件中的内部的属性和方法，需要使用useImperativeHandle（ref,()=>{return(返回的是什么都会被ref 对象获取到) }）**

- 当调用的时函数的类子组件时： 直接在函数父组件中 加入ref={子组件的变量或者属性} 即可获取对应 的子租价的属性和值

  

## useMemo

> 用于**缓存计算结果**，仅在依赖项发生变化时重新计算。避免在每次渲染时都执行昂贵的运算

useMemo（callback,[依赖变量]）

- 第一次渲染的时候，callback 会执行，后期只有 依赖发生变化，callback 才会再执行，每一次把callback 执行的返回结果赋值给 xxx
- useMemo 具备缓存效果，在依赖的状态值没有改变，callback 没有 触发执行的时候，xx 获取的是上一次计算出来的结果（计算缓存）
  - ​    作用：是一个优化的Hook 函数， 如果函数组件中，有消耗性能、时间的计算操作，则尽可能的使用useMemo 缓存起来设置对应的依赖

| 特性         | `useMemo`                              | `useCallback`                                       |
| :----------- | :------------------------------------- | :-------------------------------------------------- |
| **返回值**   | 缓存的**任何值**（对象、数组、数字等） | 缓存的**函数**                                      |
| **语法**     | `useMemo(() => value, deps)`           | `useCallback(fn, deps)`                             |
| **等价关系** | -                                      | `useCallback(fn, deps)` ≈ `useMemo(() => fn, deps)` |
| **使用场景** | 缓存昂贵计算结果                       | 缓存函数引用                                        |

## usecallback

> 用于**记忆化函数**，避免在每次渲染时重新创建同一个函数。只有当依赖项发生变化时，才重新生成函数。

​	在函数组件中，**每次渲染都会重新创建内部函数**。若将此类函数作为 prop 传给子组件（尤其是 `React.memo` 优化的组件），即使函数逻辑未变，**引用变化也会触发子组件重渲染**。
`useCallback` 通过保持函数引用稳定，解决此问题。

useCallback不能乱用，并不是所有的组件内部的函数，都要其处理会更好

1. 虽然可以减少了堆内存的开辟，但是useCallback本省也有自己的处理逻辑和缓存机制，这个也消耗时间
2. 如何使用呢：
   1.  父组件嵌套子组件，父组件要把一个内部的函数，基于属性传给子组件，此时传入这个方法，我们基于useCallback 处理一下会更好 

诉求：

-  当父组件更新的时候，因为传递的子组件的属性仅仅是一个函数（特点：基本应该是不变的），所以不想再让子组件也跟着更新了
  - 第一条：传递的 子组件的属性（函数），每一次需要是相同的堆内存地址（是一致的），基于useCallback 处理
  - 第二条：在子组件内部也要做一个处理，验证父组件传递的属性是否发生改变，如果没有改变，则让子组件不能更新，有变化才需要更新，继承React.PureComponent 即可（shouldCompnentUpdate中对新老属性做了浅比较）  （该方法属于类组件）  
  -  第三条：如果是函数组件，那么则是基于React.memo 函数，对新老传递的属性做比较，如果不一致，则执行函数组件，如果一致，则不让子组件更新  





## useState	

- `useState` 的 **setter（如 `setX`）调用是同步的**，但 **组件重新渲染是异步调度的**。这是 React 精心设计的机制，需精准理解“同步入队”与“异步渲染”的区别

  -   也就是说，在同步中多次调用setState，第一次他会把需要更新 值放在更新队列中，直到函数的上下文执行完毕才统一更新更新队列，并通知视图渲染    

  -     可以使用flusySync（）强制 更新当前更新队列

- `setState` 同步入队，异步渲染；当前闭包中的 state 是快照，函数式更新是获取最新值的正确方式。

React Hooks 通过 **Fiber 节点的单向链表**按调用顺序存储 Hook 对象，每个 Hook 维护自己的状态和更新队列，由 **Scheduler** 统一调度实现批量更新，从而将状态管理与组件实例解耦。

**关键点**：Hooks 的调用顺序必须稳定，否则会导致状态错乱（这也是为什么不能在条件、循环中调用 Hooks）。

基本源码原理如下代码： 

```js
var _state;
function useState(initialValue){
    if(typeof  _state === "undefined") _state = initialValue;
    var setState=function setState(value){
        _state=value;
    };
    return [_state,setState];
}
```

- 执行setState方法的时候，传递的是啥，就把状态“整体”改为啥值，并不会象类组件中的this.setState 一样，支持部分状态的更新
  -   处理办法就是，将存储的值进行解构出来 

🆚 与类组件 `setState` 对比

| 特性                       | `useState`setter         | `this.setState`(类组件)             |
| :------------------------- | :----------------------- | :---------------------------------- |
| **调用行为**               | 同步入队                 | 同步入队                            |
| **当前 state 读取**        | 闭包快照（不变）         | `this.state` 仍为旧值（需回调获取） |
| **对象更新**               | ❌ 不合并（需手动展开）   | ✅ 浅合并                            |
| **批处理范围 (React 18+)** | 所有上下文               | 所有上下文                          |
| **获取新值方式**           | `useEffect` / 函数式更新 | 回调函数 / `componentDidUpdate`     |




## useRef 

> 返回一个可变的 `ref` 对象，其 `.current` 属性在组件的整个生命周期内保持不变。常用于**存储与渲染无关的可变值**（如计时器 ID、DOM 元素、取消请求的控制器等） 
>
> - 该控制器实例**不应触发组件重新渲染**（改变它不需要更新 UI），也不应被每次渲染重置
> - 使用 `useRef` 是最合适的方案：它保存的值在多次渲染间持久存在，且修改 `.current` 不会引起重绘，性能优越
> - 如果不使用 `useRef` 而用 `useState` 存储控制器，每次取消时设置状态会导致组件重新渲染，造成不必要的性能损耗。



| 特性           | 说明                                                       |
| :------------- | :--------------------------------------------------------- |
| **持久引用**   | 组件整个生命周期内返回同一个 ref 对象                      |
| **不触发渲染** | 修改 `.current` 不会引发组件更新（与 `useState` 本质区别） |
| **存储任意值** | 可存 DOM 节点、计时器 ID、上一次状态等                     |
| **类型安全**   | TypeScript 中需显式声明泛型类型                            |

简单来说，它主要解决两个问题：

1. **存储跨渲染周期的可变值**：当你需要记住一个值，但又不想在它改变时触发组件重新渲染时使用。

   - 这是 `useRef` 最常见的用法之一。它与 `useState` 最大的区别是：**当 `ref.current` 的值发生变化时，组件不会重新渲染**。

2. **获取 DOM 元素的引用**：让你能直接操作真实的 DOM 节点（比如聚焦输入框、播放视频等）

   -  这是 `useRef` 另一个核心功能。通过给 JSX 元素的 `ref` 属性赋值，可以获取到该 DOM 节点，从而直接调用原生 DOM 方法

     
   
     










# 合成事件

==**语法是基于 onXxx={函数}进行事件绑定**==

**this值的处理**

- 当绑定的不再是箭头函数而是普通函数，当调用该普通函数时需要 使用this.xxx，此时**this 的值是undefined**而不是我们需要的对象或者实例本身；那**该如何解决**
  - 可以基于js中的bind 方法，预先处理函数中的this 和实参（this.普通函数.bind(this)）
    - 只要该方法通过 bind 处理了，那么最后一个实参，就是传递的合成事件对象
    - bind 还可以预先传参（通常传入的参数和实际参数个数不符合时，优先匹配最右侧信息）
  - 也可以直接使用箭头函数；代表了当前上下文的实例对象    
  - 或者也可以直接声明该函数为箭头函数   

**合成事件对象**

SyntheticBaseEvent 合成事件对象， react 内部特殊处理，把各个浏览器的事件对象统一化后，构建的一个事件对象

-   ```jsx
        handle2 = (ev) => {
            console.log(this);
            console.log(ev); // ev: SyntheticBaseEvent 
        };
    ```

- 合成事件对象中，也包含了浏览器内置事件对象中的一些属性和方法（常用的基本有）

  - clientx/clienty
  - pagex/pagey
  - target
  - type
  - preventDefault
  - stopPropagation
  - …..
  - nativeEvent: 基于这个属性，可以获取浏览器内置原生的事件对象

## 合成事件原理 - 事件传播

> - 例如： 一个容器中，很多元素都要在点击的时候做一些事情
>  - 事件委托： 只需要给容器 做一个事件绑定（点击内部的任何元素，根据事件的冒泡传播机制，都会让同期的点击事件也触发，我们在这里，根据**事件源**，做不同的事情就可以了）
>   - 限制：当前操作的事件必须支持冒泡传播机制才可以
>     - 例如： mouseenter / mouseleave 等事件没有冒泡 传播机制的
>   - 如果单独做到事件绑定中，做了事件传播机制的阻止，那么事件委托中的操作也不会生效！！！



事件具备传播机制，例如：当触发inner 的点击行为的时候

1. 从最外层向最里层逐一查找（捕获阶段：分析出路径）
2. 把事件源（点击的这个元素）的点击行为触发（目标阶段）
3. 按照捕获阶段分析出来的路径，从里到外，把每一个元素的行为也触发（冒泡阶段）   

从这里也能看出事件的传播机制是： **先捕获后目标再冒泡**



- ev.stopPropation(): 阻止事件传播，包含捕获和冒泡
- ev.stopImmediatePropagation() :立刻阻止当前的事件的其他方法未执行的不再执行（同级）

## 合成事件原理-事件委托



> 事件委托： 
>
>   利用事件的传播机制，实现的一套事件绑定的处理方案；根据**事件源target**，做不同的的事情就可以了



优势：

- 提高JS 运行的性能，并且把处理的逻辑都集中到一起
- 某些需求必须基于事件委托处理，
- 给动态绑定的 元素做事件绑定

### 合成事件原理

> 合成事件处理原理：
>
> - “**绝对不是**”给当前元素基于addEventListener 单独做的事件绑定，React 中的合成事件，都是基于“**事件委托**” 机型处理
>   - 在react17及以后版本，都是委托给 #root 这个容器（捕获和冒泡都做了委托）
>   - 在17版本以前，都是委托给document 容器的（且只做了冒泡阶段的委托） 
>   - 对于没有事件传播机制的这样的一个事件，才是单独做事件绑定 ；例如： onMouseEnter \ onMouseLeave       



**在组件渲染的时候**,如果发现JSX元素属性中有 onXxx/onXxxCapture 这样的属性,不会给当前元素直接做事件绑定,只是把绑定的方法赋值给 元素的相关属性!!例如:

```jsx
outer.onClick=() => {console.log('outer 冒泡「合成」');}

outer.onClickCapture=() => {console.log('outer 捕获「合成」');}
```



DOM 零级事件绑定是 outer.**onclick**, 而上述是大写的outer.**onClick** 绑定，故此，他不是给当前元素基于addEventListener 单独做的事件绑定，而它是基于事件委托处理的

然后对#root这个容器做了事件绑定「捕获和冒泡都做了」

​    **原因:**因为组件中所渲染的内容,最后都会插入到#root容器中,这样点击页面中任何一个元素,最后都会把#root的点击行为触发!! 而在给#root绑定的方法中,把之前给元素设置的onXxx/onXxxCapture属性,在相应的阶段执行!!

**其基本执行源码如下所示：** 

```jsx
< script >

const root = document.querySelector('#root'),
      outer = document.querySelector('#outer'),
      inner = document.querySelector('#inner');

// 经过视图渲染解析,outer/inner上都有onXxx/onXxxCapture这样的属性

outer.onClick = () => { console.log('outer 冒泡「合成」')}
outer.onClickCapture = () => { console.log('outer 捕获「合成」')}
inner.onClick = () => {console.log('inner 冒泡「合成」')}
inner.onClickCapture = () => {console.log('inner 捕获「合成」')}

// 给#root做事件绑定
    
root.addEventListener('click', (ev) => {
    let path = ev.path; // path: [事件源->....->window] 所有祖先元素

    [...path].reverse().forEach(ele => {

        let handle = ele.onClickCapture;
        if (handle) handlex();  // handlex(),如果不经过处理，方法中的this 是undefined,如果是箭头函数，则找函数上下文中的this
      });
}, true);

root.addEventListener('click', (ev) => {
    let path = ev.path;

    path.forEach(ele => {

        let handle = ele.onClick;
        if (handle) handle();
       });
}, false);
    
</script>
```



1. 视图渲染的时候，遇到合成事件绑定并没有给元素做事件绑定而是给元素做了设置对应的属性（合成事件属性）
2. 给#root做了事件绑定 ，在#root 上绑定的方法执行，把所有规则的路径中，有合成事件属性的都执行即可（捕获和冒泡）



所谓合成事件绑定，其实并没有给元素本身做事件绑定，而是给元素设置 onXxx/onXxxCapture 这样的合成事件属性。当事件行为触发，根据原生事件传播机制，都会传播到#root 容器上， react 内部给#root 容器做了事件绑定（捕获&冒泡）

当react内部绑定的方法执行的时候，会根据ev.path 中分析的路径，依次把对应阶段的onXxx/onXxxCapture 等事件合成属性触发执行 ====> 合成事件是利用事件委托（事件传播机制）完成的！！！



### 合成事件机制

1. ev.stoPropagation():  合成事件中的“阻止事件传播”, 阻止原生的事件传播 & 阻止合成事件中的事件传播。 
2. ev.nativeEvent.stopPropagation(); 原生事件对象中的“阻止事件传播”；只能阻止原生事件 的传播



在16版本中，合成事件的处理机制，不再是把事件委托给#root元素，而是委托给docuent 元素，并且只做了冒泡阶段的委托，在委托的方法中，把 onXxx/onXxxCapture 合成事件属性进行执行

​       



# React样式私有化

## 基本方案

> 组件之间将多个组件合并在一个组件中时，其组件内的各个样式会混乱所以需要样式的私有化处理
>
> - 一般使用最多的是CSS Modules 的样式对象  **Xxx.modules.scss （推荐）**

- **内联样式**： 内联样式就是jsx 元素中，直接定义行内的样式 style={{……..}}

- **css  modules （推荐）**:  css 的规则是全局的，任何一个样式规则，都对整个页面有效，产生局部作用域的唯一方法，就是使用一个独一无二的class 名字，这就是css module 的做法， CSS Modules 的核心设计是**局部作用域** ，
  
  - **名称一般为： xxx.module.scss文件**，那么，导出该样式必须赋予一个对象，使用  **styles.xxx** 调用对应样式即可   
  - 全局样式；加入 :global(.clearfix),使用global 包裹起来。这样样式就 不经过编译了
  - 继承样式 使用 composes
  
  **ts 文件中**  使用 这种写法会导致 对象.xxx 属性时，出现未知声明错误TS2339 报错。无法选中属性样式。解决措施：
  
  ```ts
  先添加依赖： yarn add -D sass
  
  在项目根目录创建 src/global.d.ts：
  // 支持 CSS Modules（.module.scss）
  declare module '*.module.scss' {
    const classes: { readonly [key: string]: string };
    export default classes;
  }
  
  // 可选：支持全局 SCSS（非 Modules，如 reset.scss）
  declare module '*.scss' {
    const content: Record<string, string>;
    export default content;
  }
  
  ```
  
  ```json
  tsconfig.json 确保包含声明文件
  {
    "compilerOptions": { ... },
    "include": ["src/**/*", "src/global.d.ts"] // 确保声明被加载
  }
  ```
  
- React JSS （推荐使用）:  实质是创建了一个对象，最终调用对象的方式进行样式的设置

  1.  导入依赖，创建对象，调用对象 ：import {createUseStyles} from 'react-jss'

  - 优点是可以实现一些动态化的实质性动态修改，可以作为函数进行样式的返回   15~21

```jsx
import React from 'react'
import {render} from 'react-dom'
import {createUseStyles} from 'react-jss'
// 1、创建样式
const useStyles = createUseStyles({
  myButton: {
    color: 'green',
    margin: {
      // jss-plugin-expand插件让语法可读性更高
      top: 5, // jss-plugin-default-unit插件补全单位
      right: 0,
      bottom: 0,
      left: '1rem'
    },
    '& span': props=>{
        return{
                 // jss-plugin-nested 插件将样式应用到子节点
             fontWeight: 'bold' // jss-plugin-camel-case插件将fontWegith转化为font-weight
            fontSize: props.size +'px',
            color: '#000'
        };
    }
  },
 myLabel: {
    fontStyle: 'italic'
  },
})
 						
// 2、使用这些样式定义组件，并将其传递给classes属性，使用它来分配作用域类名
const Button = ({children}) => {
  const classes = useStyles({
      
      size: 14,
      color: 'orange'
      
  })  // 使用样式
  return (
    <button className={classes.myButton}>
      <span className={classes.myLabel}>{children}</span>
    </button>
  )
}
// 3、使用组件
const App = () => <Button>Submit</Button>
 
render(<App />, document.getElementById('root'))
```



## Hoc 高阶组件处理

- **高阶组件**就是一个函数，它接收一个组件作为参数，返回一个新组件 ,

  ### 1. 作用

  - **复用组件逻辑**：比如权限校验、日志埋点、数据获取、样式包装等。
  - **横切关注点**：把多个组件共用的逻辑抽离出来，不污染原组件。

```tsx
class Menu extends React.Component{
    render(){
        let {box,list} =this.props;
        return<div className={box}>
        <ul className={list}>hello world</ul>
        </div>
    }
};

// 创建一个代理组件： 获取基于ReactJSS  编写的样式，把获取的样式基于属性传递给类组件
const PorxyComponent =function ProxyComponent (Component){
    // Component : 真实要渲染的组件 （Menu）
    // 方法执行要返回的一个函数组件： 我们基于export default 导出的是这个组件，调用也是这个组件HOC
    return function HOC(props){
        let styles=useStyles();
        return <Component {...props} {...styles} />
    }
}
export default ProxyComponent (Menu);
```





## styled-components(推荐使用)

> 目前在react 中，还流行css-in-js 的模式，也就是把css 像js 一样进行编写； 其中较为常用的插件就是 `styled-components`
>
> - yarn  add styled-components
> - 对应官网可以参考： [官网](https://styled-components.com/docs/basics#getting-started)

1. 导入  styled-components 插件中的 styled
2. 基于 `styled.标签名` 这种方式编写需要的样式
   1. 样式要写在 “ES6模板字符串” 中
   2. 返回并且导出的结果是一个自定义的组件 
   3. 安装插件： styled-components

```js
 export const NavBox= styled.nav
   background-color: lightblue;
   width:300px;
   .title{
       font-size:20px;
       color:red;
       &:hover{
           color: green;
       }
   }
```









# 类的装饰器

> 类的装饰器在类声明之前被声明，可以用来监视，修改或者替换类的定义
>
> 引入插件支持该语法（webpack 中的babel 支持装饰器）
>
> - yarn add @babel/plugin-proposal-class-properties @babel/plugin-proposal-decorators
> - 修改bable配置项
> - yarn add roadhog: 2.5.0-beta.1   解决bable语法包和插件之间的兼容性问题

**在package.json 配置**

```json
"bable":{
    "react-app"
},
"plugins":{
    "@bable/plugin-proposal-decorators",
    {
    "legacy": true
},
"@bable/plugn-proposal-class-properties",
{
    "loose": true
}
}
```

**类的装饰器**

```js
// target: 当前装饰的这个类，同一个装饰器可以使用在多个类上
const text=(target) =>{
    target.num=100,
        // 装饰器函数执行的返回结果，会替换原有的类，。return 100; Demo 就是100了
    target.getnum=function getNum(){}
}

@test
class Demo{ }
```



**类的装饰器如何处理呢？**

同一个类可以使用多个装饰器，处理顺序是从下到上处理，而函数中，则是先按照函数从上而下外层函数执行获取函数黄诗琪之后 ，再从下而上返回

```jsx
编译后的源码
var _class;
const test = target =>{
    target.num =100;
};
let Demo =test(_calss =calss Demo {}) || _class;
```







# 属性和方法的装饰器



```markdown
const test = (target, name, descriptor) => {
  
    target:Demo.prototype
    name:'x'
    descriptor:{configurable: true, enumerable: true, writable: true, initializer: ƒ}  修饰的属性，则初始值是基于initializer函数设置的！！ 


    target:Demo.prototype
    name:'getX'
    descriptor:{configurable: true, enumerable: false, writable: true, value: ƒ}  修饰的函数，则初始值是基于value属性设置的！！ 
  
    console.log(target, name, descriptor);
};


```







# mobx5 基础及知识

> https://cn.mobx.js.org
>
> mobx 是一个简单可拓展的状态管理库，相比较于redux 
>
> 1. 开发难度低、开发代码量少、渲染性能好
>
> 想要使用mobx ，首先需要让项目支持JS 装饰器语法
>
> yarn add @babel/plugin-proposal-decorators @babel/plugin-proposal-class-properties

1. reaction &&  autorun(()=>{…}) 区别; 首先会立刻执行一次，自动建立起来依赖关系监听，当依赖的状态值变化，callback 会立刻执行
   - 检测的状态需要装饰为可检测   
   - 不同点：
     - reaction:默认不执行 ；第一个参数是一个返回数组的函数，该函数是需要检测的状态，第二参数便是callback 函数回调
     - autorun:默认执行 

函数组件时没有装饰器的，但是可以直接使用observer() 包裹在该函数中调用即可

```js
import React from 'react';
import {observable,action} from 'mobx';
import {observer} from 'mobx-react';

// 创建一个公共容器
class Store{
    // 公共状态
    @observable num=10;
    //修改公共状态的方法
    @action change(){
        this.num ++;
    }
}
let store =new Store;

@observer
export default class Demo extends React.Component{
    render(){
        return<div>
            <span>{store.num</span>
            <br/>
            <button onClick={()=>{
                store.change();
            }}>按钮</button>
            </div>
    }
}
===================================函数组件=======================================
export default  oberver(
   function Demo {
     render(){
        return<div>
            <span>{store.num</span>
            <br/>
            <button onClick={()=>{
                store.change();
            }}>按钮</button>
            </div>
    })
}
```







# 路由管理 v5

> react-router-dom5.3.4 ： https://reactrouter.com/en/main

1.  基于HashRouter把所有要渲染的内容包起来，开启HASH 路由

   HashRouter  or BrowwerRouter  >  =  router > routes > route

   1.  Link 实现路由 切换，跳转的组件

      1.  最后渲染完毕的结果依然是A标签；可以根据路由模式，自动设定点击A 切换的方式  
      
      ```jsx
      <Link to='/'>A</Link>
      ```

   出现首个组件页签依然会显示，该如何解决呢？

    1. 方案一： 使用 `<Switch>`(v5)  或 `<Routes>`(v6) 包裹路由（推荐），`<Switch>` or  `<Routes>` 会排他性匹配。一旦找到一个匹配的 `<Route>`，它就会停止检查后面的路由。这可以有效防止多个组件同时渲染。 
    2. 方案二： 确保 `<Route>` 使用 `exact`（仅适用于根路径）；如果你不使用 <Switch>，那么必须为根路径 “/” 的 <Route> 添加 exact，否则它会匹配所有以 / 开头的路径（如 /b, /c 等

   ```jsx
   <div className="context">
       <Route exact path="/" component={A}/>
       <Route path='/b' component={A} />
       。。。。。
       <Redirect to="/"/>
   </div>
   ```


## 专属路由表管理机制

```js
router.jsx

const routes =[{
    redirect： true,
    from:'/',
    to: '/a',
    exact: true
},{
    name:'a',
    path:'/a',
    component: A,
    meta:{},
    children: AA
  }
]

export default routes;
```

循环遍历该路由信息 (动态设定路由)

```jsx
import React, { Suspense } from "react";
import { Switch, Route, Redirect } from 'react-router-dom';

router -> v5

调用组件的时候，基于属性传递路由表进来，我们根据路由表，动态设定路由的匹配规则 
const RouterView = function RouterView(props) {
    // 获取传递的路由表
    let { routes } = props;
    return <Switch>
        {/* 循环设置路由匹配规则 */}
        {routes.map((item, index) => {
            let { redirect, from, to, exact, path, component: Component } = item,
                config = {};
            if (redirect) {
                // 重定向的规则
                config = { to };
                if (from) config.from = from;
                if (exact) config.exact = true;
                return <Redirect key={index} {...config} />;
            }
            // 正常匹配规则
            config = { path };
            if (exact) config.exact = true;
            return <Route key={index} {...config} render={(props) => {
                /// 统一基于RENDER函数处理，当某个路由匹配，后期在这里可以做一些其它事情
                /// Suspense.fallback：在异步加载的组件没有处理完成之前，先展示的Loading效果！！
                return <Suspense fallback={<>正在处理中...</>}>
                    <Component {...props} />
                </Suspense>;
            }} />;
        })}
    </Switch>;
};
export default RouterView;
```



## 路由懒加载

> 实现的目的是它将不同路由对应的组件拆分成独立的代码块，只有在用户访问特定路由时才加载对应的代码，从而减少首屏加载的资源体积，提升性能

```js

const routes =[{
    name:'a',
    path:'/a',
    component:  lazy( ()=>{
        return import ('../vies/B');
    }),
    或者
    component: lazy(()=>import('../vies/B,'),
    meta:{},
    children: AA
   }
]
```



然而，处理懒加载是异步的，需要时间去加载，这个时候就需要使用 Suspense  标签包裹起来该路由,并指定 `fallback`（加载过程中显示的 UI，比如 loading 提示）

```jsx
component : lazy(()=>import(/* webpackChunkName:"Achild" */ '../views/a'))
```

## 在组件中获取路由对象

在react-router-dom v5中，基于Route 路由匹配渲染的组件，路由默认给每个组件传递三个属性: 

<Route path='/a' component={A}>

- history ：路由导航与历史管理：

  • `push(path, [state])`, `replace(path, [state])`
  • `go(n)`, `goBack()`, `goForward()`
  • `listen(callback)`, `block(prompt)` 

- location  ：当前 URL 信息：

  • `pathname`, `search`, `hash`
  • `state`: 跳转时携带的状态（如 `history.push('/next', { from: 'home' })`）
  • `key`: 唯一标识（用于滚动恢复等） 

- match ： 路由匹配信息：

  • `params`: 动态参数（如 `/user/:id` 中的 `{id: "123"}`）
  • `path`: 原始路径模式（如 `"/user/:id"`）
  • `url`: 匹配的实际 URL（如 `"/user/123"`）
  • `isExact`: 是否完全匹配

后期我们基于props/this.props 获取传递的属性值， 在render 中可以获取传递的属性，也可以通过hook 函数获取

当不是通过route 渲染的，我们将如何获取呢？

- 基于函数高阶组件，自己包裹一层进行处理

```jsx
class HomeHead extends React.Component{
    render(){
       return <></> 
    }
}

const Hadle = function Handle(Component){
    return function Hoc(props){
        这里面获取到对象
        return <Component {...props} />
    }
}
export default Handle(HomeHead)
```

- 在react-router-dom v5 版本中，自带了一个高阶组件withRouter，就是用来解决不是通过route 渲染的组件我们该如何获取这三个属性的这个问题的

```jsx
export default withRouter(HomeHead);
```

## router 传参或跳转

路由跳转方案一共有两种，跳转过程中传参

- 通过link跳转

- 编程式： 

  ```jsx
  history.push('/c');
  history.push({
      pathname: '/c',
      search: '', // 存储的是问号传参信息，要求是url encoded 字符串
      state:{}
  });
  history.replace('/c')
  
  需要注意的是，在search 中只能是 url encoded 字符串，如果需要使用对象则需要借助qs 库进行转化
  import qs from 'qs';
  search: qs.stringify({
      id:100,
      name:'yangkaihu'
  })
  ```

如何获取传递过来的值呢？

- 通过 Hook 函数： useloaction

  ```jsx
  import {uselocation，useRouteMatch，useParams} from 'react-route-dom'
  import qs from 'qs'
  const C = function C(){
       const loaction = useLocatio();
       const match= useRouteMatch();
       const params =useParams();  直接获取对象
      match.params; 是一个对象，是url 传参的存储
      let query =qs.parse(location.search.substring(1));
  }
  
  或者通过URLSearchParams 来处理
  let usp = new URLSearchParams(location.search);
  usp.get('name')
  ```

  ```tsx
  {
      name:'a',
      path:'/a/:id?/:name?', // url 路径传参配置
      component:  lazy( ()=>{
          return import ('../vies/B');
      }),
      或者
      component: lazy(()=>import('../vies/B,'),
      meta:{},
      children: AA
  }
  ```
  
  

- 隐式传参

  - 传递的信息不会显示在URL 地址中，安全美观也没有限制
    - 在目标组件内刷新，传递的信息就丢失了

  ```jsx
  history.push({
      pathname: '/c',
      state:{
          id: 100,
          name:yangkaihu
      }
  })
  在目标组件内获取
  const loaction= useLocation();
  location.state;
  ```

**Navlink 和link 的区别**

> 都是实现路由跳转，语法上基本一样
>
> - 每次页面加载或者路由切换完毕，都会拿最新的路由地址，和NavLink 中的 to 指定的地址（或者pathname 地址） 进行匹配
>   -    默认会设置active 渲染样式类，可通过activeClassName  重写设置选中的样式或者类名
>   - 故此，我们可以给选中的导航设置对应的样式



# 路由管理v6 

> v6（**v6.21.1**）中
> -  移除switch 、(redirect   —–> 代替方案：Navigate) 以及 (withRouter —–> 代替方案：自己写一个)
> -  v6 中，路由的包裹依次是  **<BrowserRouter>（Router）> <Routes> > <Route>**

一般路由管理

```tsx
import App from '../App'
import Home from '../view/Home'
import About from '../view/About'
import {BrowserRouter ,Routes,Route，Navigate} from "react-router-dom";

一般路由配置： 

const BaseRouter =()=>(
    <BrowserRouter>
      <Routes>
          <Route path="/" element={<App />}>
              <Route index= true path='/' element={<Navigate to='/home' />}/> // 重定向
              <Route path="/home" element={<Home />}></Route>
              <Route path="/about" element={<About />}></Route>
          </Route>
      </Routes>
    </BrowserRouter>
)
export default BaseRoute
```



## 路由表统一管理

> 在react-router-dom v6中，路由都是基于<Route> 匹配渲染，当把它写成一个数组的形式时，这个时候我们有两种方式可以将数组进行基于 ==<Route>== 标签的渲染  ：

1.  #### 第一种方式：使用Hook函数

   -   ==使用 useRoutes== ，它**必须**在 **Router 上下文（如 `<BrowserRouter>`）内部**调用，并且**返回一个可渲染的 React 元素（或 null）**，你需要**直接把它放在 JSX 中 return 出去**

     -   定义路由数组

         ```tsx
         import { Navigate } from "react-router";
         import { lazy } from "react";
         
         const withSuspense = (Component: LazyExoticComponent<ComponentType>) => (
             <Suspense fallback={<div>Loading。。。</div>}>
                 <Component/>
             </Suspense>
         )
         
         
         const MainLayout = lazy(() => import("@/pages/page1.tsx"));
         // 注意顺序：精确匹配的 "/" 在前，通配符 "*" 在后
         const Aroutes = [
           {
             path: "/",
             element: <MainLayout />,
           },
           {
             path: "*",
             element: <Navigate to="/" replace />,
           },
         ];
         
         export default Aroutes;
         ```

     - 在App 组件中 使用useRoutes

       ```tsx
       import { useRoutes } from "react-router-dom";
       import Aroutes from "./routes";
       import { Suspense } from "react";
       
       function App() {
         // ✅ 调用钩子，获取匹配当前 URL 的元素
         const outlet = useRoutes(Aroutes);
       
         // ✅ 直接渲染 outlet，并包裹 Suspense（因为里面有 lazy 组件）
         return <Suspense fallback={<div>Loading...</div>}>{outlet}</Suspense>;
       }
       
       export default App;
       ```

     - 在入口 文件（main.tsx）中使用Router 包裹 App

       ```tsx
       import React from "react";
       import ReactDOM from "react-dom/client";
       import { BrowserRouter } from "react-router-dom";
       import App from "./App";
       
       ReactDOM.createRoot(document.getElementById("root")!).render(
         <BrowserRouter>
           <App />
         </BrowserRouter>
       );
       ```

   - ==使用 createBrowserRouter + RouterProvider==，这种方式下，你定义的是**路由对象数组**，然后交给 `createBrowserRouter` 生成 router 实例，再用 `<RouterProvider>` 渲染

     -   在入口文件中

       ```tsx
       import { RouterProvider } from "react-router-dom";
       import routes from "./routes";
       
       const router = createBrowserRouter(routes); // 注意这里接收数组 routes
       
       ReactDOM.createRoot(document.getElementById("root")!).render(
         <RouterProvider router={router} /> // 传入 router 实例
       );
       ```

     

   - 当路由数组对象中 包含了 子路由时 （父子路由），就需要使用到了import { Outlet } from "react-router-dom" 

     >  在哪个组件内部包含了子组件路由，{Outlet} 就在该父组件内

     | 情况                                        | 是否使用 `<Outlet />` |
     | :------------------------------------------ | :-------------------- |
     | 有公共布局（如后台管理、商城首页头部+底部） | **必须用**            |
     | 所有页面完全独立，无共享 UI 元素            | **不需要**            |

   

   两种方式的对比（帮助选择）

   

   | 特点                   | 方式一（`useRoutes`）                       | 方式二（`RouterProvider`）                                   |
   | :--------------------- | :------------------------------------------ | :----------------------------------------------------------- |
   | 需要 `<BrowserRouter>` | 是                                          | 否                                                           |
   | 路由定义位置           | 在组件内部调用 `useRoutes`                  | 在外部定义数组，传给 `createBrowserRouter`                   |
   | 渲染位置               | 在组件 JSX 中渲染 `useRoutes` 返回值        | 根节点渲染 `<RouterProvider>`                                |
   | 懒加载 Suspense        | 可在组件外统一包裹，或在路由 element 里包裹 | 必须在每个路由的 `element` 里包裹（或在 `RouterProvider` 外层包裹，但不推荐） |
   | 适合场景               | 需要动态路由或嵌套路由时更灵活              | 静态路由、代码分隔更清晰                                     |



2. 第二种方式：将该导出的数组 Aroutes 通过 map 遍历组建 成 <Route> 渲染格式

3. 路由懒加载： 

## 跳转和传参和重定向

1. 跳转路由

   -   编程式跳转路由

     ```tsx
     编程时导航； 取消了history 对象，基于navigate 函数实现路由跳转 和传参
         import {useNavigate} from 'react-router-dom'
         const navigate =useNavigate();
         navigate({
              pathname: '/a',
              search: "", // 显示问号传参
              state:{}// 隐式问号传参，基于qs 转化字符串
         })
     获取该传入进来的参数使用 useSearchParams() 函数 或者使用 new URLSearchParams(location.search)，或者直接使用 useParam()函数
     ```

   - Link or NavLink  跳转

     ```tsx
     <Link / NavLink  to="/a"> 点击跳转路由
     ```



在react-router-dom v6中，虽然基于<Route> 匹配渲染，但是不会基于属性将 history、location、match传递给组件，想获取相关的信息，我们只能基于Route-Hook 函数处理
  + 首先确保，需要使用Hook 的组件，是在Router （HashRouter or  BrowserRouter）内部包着的

  + 只要<Router>内部包裹的组件，不论是否是基于<Route>匹配渲染的，默认都不可能再基于props 获取相关的对象信息

     为了在类组件中也可以获取路由信息：    
       1.我们在构建路由表的时候，我们会想办法： 继续让基于<Router> 匹配渲染的组件，可以基于属性获取需要的信息
       2.不是基于<Route>匹配渲染的组件，我们重写withRouter（v6 中干掉了这个API），让其和基于<Route>匹配渲染的组件具备相同的属性
     
     在 react-router-dom v6 中，常用的路由 Hook函数:
     
         + useNavigate -> 代替 v5 中的 useHistory：实现编程式导航
         + useLocation（v5 中也有）：获取 location 对象信息 pathname/search/state....用于在函数组件中安全、响应
         式地访问当前路由信息。useLocation 是 React Router 的“路由信息监听器”，让你在组件中安全读取当前路由状态，并自动响应 URL 变化，是构建动态路由交互的关键工具
         
         + useSearchParams（新增的）：获取问号传递参点信息，获取结果是一个 URLSearchParams 对象
         + useParams（v5 中也有）：获取路径参数匹配的信息
         + useMatch (pathname) -> 代替 v5 中的 useRouteMatch（v5 中的这个 Hook 很有用，可以基于 params 获取路径参数匹配的信息；但在 v6 中，这个 Hook 需要我们自己传递地址，而且 params 中也不能获取匹配的信息，用得比较少了！！







# 封装企业级fetch请求库①

### axios 数据交互解决方案

> Axios 是一个基于 **Promise** 的 HTTP 客户端，适用于浏览器和 Node.js 环境，支持拦截请求/响应、自动转换 JSON、取消请求等强大功能。
>
> **Axios = Promise 封装的 HTTP 客户端**
>            ✅ 浏览器 + Node.js 双端支持
>            ✅ 自动 JSON 转换 | 拦截器体系 | 取消请求 | XSRF 防护
>            ✅ **关键优势**：企业级项目中**统一管理请求逻辑**的能力（拦截器链是灵魂）
>
> **安装 axios: yarn  add axios**
>
> ✨ **终极建议**：
> **“小项目用 Fetch + 工具函数封装，中大型项目用 Axios + 拦截器体系 + 上层状态管理”**
> 技术无绝对优劣，**匹配团队能力与项目复杂度**才是关键！

✅ **最佳实践建议**

- 项目中**始终使用实例**（`axios.create`）统一管理配置
- 通过**拦截器**集中处理认证、错误、加载状态
- **async/await + try/catch** 使代码更清晰
- 封装业务请求函数（如 `userApi.getUser()`），避免散落 axios 调用



🔑 高频实用技巧

```tsx
index.tsx
/*
*  创建axios 实例
* */
import axios from "axios";

const instance =axios.create({
    /*
    * 请求路径的抽取
    * */
    baseURL: "http://tech.wolfcode.cn:23683",
    /*
    * 每次请i去的国企实践，这次请求默认为20s 之后这个请求就是失败了的
    *
    * */
    timeout:20000
})

/*
*  请求拦截器
* */
instance.interceptors.request.use(config =>{
    return config
},err =>{
    return Promise.reject(err)
});


/*
* 响应拦截器
* */

instance.interceptors.response.use( res=>{
    return res.data
}, err =>{
    return Promise.reject(err)
})


export default  instance;

```

```tsx
api.ts

import request from "@/request/index.tsx";

/*
* 请求中，请求参数和返回的类型都需要进行约束
* */
export const  CaptchaAPIRes = ():Promise<CaptchaAPIRes> =>request.get("/prod-api/captchaImage")
```



### fetch 语法

```markdown
/*
向服务器发送数据请求的方案：
  第一类： XMLHttpRequest
     + ajax: 自己辨析请求的逻辑和步骤
     + axios: 第三方库，对XMLHttpRequest 进行封装（基于promise 进行封装）
  第二类： fetch
     ES6 内置的API，本省 即是基于promise ，用权限的方案实现客户端和服务器端的数据请求
     + 不兼容IE
     + 机制的完善度上，还是不如XMLHttpRequest 的，（列入： 无法设置超时时间。没有内置的请求中断的处理）
  第三类： 其他方案。主要是跨域为主
     + jsonp
     + postMessage
     + 利用img的src 发送请求，实现数据埋点和上报   

let promise 实例(p)=fetch(url,配置项)
   + 当请求成给，p 的状态是fulfilled, 值是请i去回来的内容，如果请求失败，p 的状态是rejected ，值是失败原因
   + fetch  和 axios 区别：
       ++ 在fetch 中，只要服务器有反馈信息，都说明网络请求成给，组后的实例p 都是fulfilled
       ++ 在axios 中， 只有返回黄台吗是以2开始的，才会u让实例是成功状态，只有服务器没有任何反馈，实例p 才是rejected
配置项： 
   + method: 请求的方式，默认是GET(GET、HEAD、DELETE、OPTIONS、POST、PUT、PATCH)  
   + mode  请求模式： (no-cors、*cors、 same-origin)
   + catch: 缓存： 默认default, (*default,no-catche,reload,force-catche,only-if-cached)
   + credentials 资源凭证(列如：cookie)(include,*same-origin,omit)
       ++ fetch 默认情况下，跨域请求中，是不允许携带资源凭证的，只有同源下才允许
       ++ include: 同源和跨域下都可以和
       ++ same-origin: 同源下才可以
       ++ omit: 都不可以
  + headers: 普通对象{}/Headers 实例
    自定义的请i去头信息
  + body: 设置请求主体信息
    只适用于Post 系列请求
    body 设置的格式有要求，
       ++ JSON 字符串 
       ++ URLENCODED application/x-www-form-urlencoded 字符串('xxx=xxx&xxx=xxx')
       ++ 普通字符串 text/plain
       ++ FormData 对象， 主要 运用在文件上传( 或者表单提交)的操作中
            let  fm = new FormData();
            fm.append('file',文件)
       ++ 二进制 或者buffer格式   
我们发现，相比axios ， fetch 没有对GET 系列请i去，问好传参的信息做特殊的处理(axios 中基于params 设置了问好参数信息，) ，需要自己手动凭借到URL的末尾才可以
*/

/*
Headers 类，头部处理(请求头或者响应头)  Headerws.protoType
  Headers.prototype
   + append 新增头信息
   + deleted  删除头部信息
   + forEach（value,key）: 迭代获取所有头部信息
   + get： 获取某个头部信息
   + has: 验证是否包含某个信息
*/
    
let head = new Headers;
  head.append('Context-Type','application/json');
 
let p = fetch('/api/getTaskList');
   console.log(p)
   headers: head
   
p.then(response =>{
   
}).catch(reson =?{

})


```





## **服务器返回状态处理逻辑**



```jsx
服务器返回的response 独享(Response 类的实例)
    私有属性
       body 响应 主题信息 ( 它是一个ReadableStream 可读流)
       headers 响应头信息 (它是Headers 类的实例)
       statuc/statusText  返回的HTTP 状态码及其描述
let p = fetch('/api/getTaskList');
   console.log(p)
   headers: head
   
p.then(response =>{
   // 进入THEN 中的时候，不一定代表成功了，可能是各种状态码
       let {headers,status,statusText} =response;
       if(/^(2|3)\d{2}$/.test(status)){
            console.log('成功'，response)
             return;
       }
       // 获取失败对象，状态码不对
       return Promise.reject({
           code: -100,
           status,
           statusText
        });
}).catch(reson =?{
          
})       
       
```



## 服务器返回状态成功处理逻辑



> Response.protoType
>
> -  arrayBuffer
> -  blob
> -  formData
> -  json
> -  text
> -  …….
>
>  这些方法即使用来处理body 可读流信息，可以把可读流替换成我们需要的格式，只不过返回值是一个promise 实例，这样可以避免返回的信息在转化中 出现问题（列如：服务器返回的是一个可读流，我们转化为json 对象肯定是不对的，此时可以 让其返回一个失败的实例即可）





```jsx


fetch(url,{
    method: 'post',
    headers:{
        'Content-Type':'application.x-www-form-urlencoded'
    }
    boyd:  qs.stringify({
      task: '我学会了fetch 操作'
})
})
```



fetch  中的请求中断



```jsx

/* fetch 中的请求中断 */
let ctrol = new AbortController();

fetch('/api/getTaskList', {
// 请求中断
    signal: ctrol.signal
}).then(response => {

    let {status, statusText} = response;
    if (/^(2/3)\d{2}$/.test(status))
    return response.json();

    return Promise.reject({

        code: -100,
        status,
        statusText
    });

}).then(value => {
    console.log('最终处理后的结果:', value);
}).catch(reason => {
//
    console.dir(reason)
});
// 立即中断请求 ctrol.abort();
```



# 封装企业级fetch 请求库②

```jsx
// 核心解构模型
http([config])
 + url 请求地址
 + credentials 携带资源凭证 *including/same-origin/omit
 + headers: null 自定义的请求头信息(格式必须是纯粹对象)
 + body: null 请求主题信息()
 + params: null  设定问好传入参数信息，
 + responseType  预设服务器退回结果的读取方式 *json/text/arrayBuffer/blob
 + signal 中断请求的信息
 
http.get/head/delete/options(url,config) 
http.post/put/patch(url,body.config)
```

**封装http请求**

```jsx
/*
 http([config])
   + url 请求地址
   + method 请求方式  *GET/DELETE/HEAD/OPTIONS/POST/PUT/PATCH
   + credentials 携带资源凭证  *include/same-origin/omit
   + headers:null 自定义的请求头信息「格式必须是纯粹对象」
   + body:null 请求主体信息「只针对于POST系列请求，根据当前服务器要求，如果用户传递的是一个纯粹对象，我们需要把其变为urlencoded格式字符串(设定请求头中的Content-Type)...」
   + params:null 设定问号传参信息「格式必须是纯粹对象，我们在内部把其拼接到url的末尾」
   + responseType 预设服务器返回结果的读取方式  *json/text/arrayBuffer/blob
   + signal 中断请求的信号
 -----
 http.get/head/delete/options([url],[config])  预先指定了配置项中的url/method
 http.post/put/patch([url],[body],[config])  预先指定了配置项中的url/method/body
 */

import _ from '../assets/utils';
import qs from 'qs';
import { message } from 'antd';

/* 核心方法 */
const http = function http(config) {
  // initial config & validate 「扩展：回去后，可以尝试对每一个配置项都做校验?」
  if (!_.isPlainObject(config)) config = {};
  config = Object.assign({
    url: '',
    method: 'GET',
    credentials: 'include',
    headers: null,
    body: null,
    params: null,
    responseType: 'json',
    signal: null
  }, config);
  if (!config.url) throw new TypeError('url must be required');
  if (!_.isPlainObject(config.headers)) config.headers = {};
  if (config.params !== null && !_.isPlainObject(config.params)) config.params = null;

  let { url, method, credentials, headers, body, params, responseType, signal } = config;
  // 处理问号传参
  if (params) {
    url += `${url.includes('?') ? '&' : '?'}${qs.stringify(params)}`;
  }

  // 处理请求主体信息：按照我们后台要求，如果传递的是一个普通对象，我们要把其设置为urlencoded格式「设置请求头」？
  if (_.isPlainObject(body)) {
    body = qs.stringify(body);
    headers['Content-Type'] = 'application/x-www-form-urlencoded';
  }

  // 类似于axios中的请求拦截器：每一个请求，递给服务器相同的内容可以在这里处理「例如：token」
  let token = localStorage.getItem('tk');
  if (token) headers['authorization'] = token;

  // 发送请求
  method = method.toUpperCase();
  config = {
    method,
    credentials,
    headers,
    cache: 'no-cache',
    signal
  };
  if (/^(POST|PUT|PATCH)$/i.test(method) && body) config.body = body;
  return fetch(url, config)
    .then(response => {
      let { status, statusText } = response;
      if (/^(2|3)\d{2}$/.test(status)) {
        // 请求成功:根据预设的方式，获取需要的值
        let result;
        switch (responseType.toLowerCase()) {
          case 'text':
            result = response.text();
            break;
          case 'arraybuffer':
            result = response.arrayBuffer();
            break;
          case 'blob':
            result = response.blob();
            break;
          default:
            result = response.json();
        }
        return result;
      }
      // 请求失败：HTTP状态码失败
      return Promise.reject({
        code: -100,
        status,
        statusText
      });
    })
    .catch(reason => {
      // 失败的统一提示
      message.error('当前网络繁忙，请您稍后再试~');
      return Promise.reject(reason); //统一处理完提示后，在组件中获取到的依然还是失败
    });
};

/* 快捷方法 */
["GET", "HEAD", "DELETE", "OPTIONS"].forEach(item => {
  http[item.toLowerCase()] = function (url, config) {
    if (!_.isPlainObject(config)) config = {};
    config['url'] = url;
    config['method'] = item;
    return http(config);
  };
});
["POST", "PUT", "PATCH"].forEach(item => {
  http[item.toLowerCase()] = function (url, body, config) {
    if (!_.isPlainObject(config)) config = {};
    config['url'] = url;
    config['method'] = item;
    config['body'] = body;
    return http(config);
  };
});

export default http;
```



































































































































































































































































































































































































