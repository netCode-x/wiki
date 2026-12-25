

# 安装Docker

### 核心安装步骤

下表汇总了从配置仓库到启动验证的完整流程：

| 步骤               | 操作说明                                                     | 关键命令                                                     |
| :----------------- | :----------------------------------------------------------- | :----------------------------------------------------------- |
| **1. 安装依赖**    | 安装 `yum-utils` 等工具包，并**禁用 CentOS 8 默认的容器模块**（`podman`），以避免冲突。 | bash<br/>sudo dnf install -y yum-utils device-mapper-persistent-data lvm2<br/>sudo dnf module disable container-tools -y<br/> |
| **2. 添加仓库**    | 添加 Docker 官方仓库。为避免网络问题，建议使用**国内镜像源**（如阿里云），速度更快更稳定。 | bash <br/># 推荐使用阿里云镜像源 <br/>sudo yum-config-manager --add-repo https://mirrors.aliyun.com/docker-ce/linux/centos/docker-ce.repo   <br/> |
| **3. 安装 Docker** | 执行安装命令。由于 CentOS 8 已停止维护，强烈建议加上 **`--nobest`** 参数，让系统自动选择兼容性最佳的可用版本，避免因依赖问题导致安装失败。 | bash <br/>sudo yum install -y docker-ce docker-ce-cli containerd.io --nobest <br/> |
| **4. 启动与验证**  | 启动 Docker 服务并设置开机自启，最后运行 `hello-world` 容器来验证安装是否成功。 | bash<br/>sudo systemctl enable --now docker<br/>sudo docker run --rm hello-world<br/> |

```shell
#!/bin/bash

set -euo pipefail

# ============================================================
# Docker 安装脚本 (CentOS/RHEL 8 系)
# 版本锁定: docker-ce 20.10.24 / containerd.io 1.6.28
# ============================================================

# sudo yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo

echo "1. 清理旧环境"
# 允许清理失败(例如系统本就没有这些包), 避免 set -e 中断
dnf remove -y docker \
              docker-client \
              docker-client-latest \
              docker-common \
              docker-latest \
              docker-latest-logrotate \
              docker-logrotate \
              docker-engine \
              'podman*' || true

echo "2. 安装仓库管理工具 yum-utils"
if ! dnf install -y yum-utils; then
  echo "错误: 安装 yum-utils 失败"
  exit 1
fi

echo "3. 添加 Docker CE 阿里云仓库"
if ! yum-config-manager --add-repo https://mirrors.aliyun.com/docker-ce/linux/centos/docker-ce.repo; then
  echo "错误: 添加 Docker 仓库失败"
  exit 1
fi

echo "4. 安装 Docker 20.10.24"
if ! dnf -y install docker-ce-3:20.10.24-3.el8 \
                     docker-ce-cli-1:20.10.24-3.el8 \
                     containerd.io-1.6.28-3.1.el8 \
                     --nobest; then
  echo "错误: 安装 Docker 失败"
  exit 1
fi

echo "5. 启动并设置 Docker 开机自启"
systemctl start docker
systemctl enable docker
docker --version

echo "6. 写入 Docker 配置文件 /etc/docker/daemon.json"
# 说明: registry-mirrors 请根据实际网络环境替换为可用的加速地址
#       公共免费源稳定性无保障, 生产建议使用云厂商内网地址或自建 Harbor
tee /etc/docker/daemon.json <<-'EOF'
{
  "live-restore": true,
  "registry-mirrors": [
    "https://docker.m.daocloud.io",
        "https://dockerproxy.com",
        "https://docker.nju.edu.cn",
        "https://docker.xuanyuan.me",
        "https://docker.1ms.run",
        "https://docker.m.daocloud.io",
        "https://hub-mirror.c.163.com",
        "https://docker.mirrors.ustc.edu.cn"
  ],
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
EOF

echo "7. 重载配置并重启 Docker"
systemctl daemon-reload
systemctl restart docker

echo "8. 验证配置"
docker info | grep -A 5 "Registry Mirrors" || true

echo "9. 端到端拉取验证"
if docker pull hello-world; then
  echo "Docker 安装与镜像拉取验证通过"
else
  echo "警告: hello-world 拉取失败, 请检查镜像加速地址或网络"
  exit 1
fi

# 安装docker-compose
echo "这是 Docker 官方推荐的方式，安装和后续升级都非常方便。继续执行以下命令安装 Docker Compose 插件"
sudo dnf install -y docker-compose-plugin

# 验证
docker compose version

if curl -L "https://github.com/docker/compose/releases/download/v5.4.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose; then
  sudo chmod +x /usr/local/bin/docker-compose
fi


#我们要做的，就是覆盖掉 systemd 的默认启动命令，让 Docker 完全按 daemon.json 的配置来
sudo mkdir -p /etc/systemd/system/docker.service.d

sudo tee /etc/systemd/system/docker.service.d/docker.conf << 'EOF'
[Service]
ExecStart=  # ExecStart= 这一行是用来清空默认的启动命令。
ExecStart=/usr/bin/dockerd  #第二行则指定了新的启动命令，不带任何 -H 参数，这样 Docker 就会去读取 daemon.json 里的配置了。
EOF

# 重载 systemd 并重启 Docker：
sudo systemctl daemon-reload
sudo systemctl restart docker

echo "Docker 安装完成"
```

### 终极方案：使用 RPM 绕过所有依赖检查

#### 步骤 1：下载所有需要的 RPM 包到本地

bash

```
# 创建临时目录
mkdir -p /tmp/docker-install
cd /tmp/docker-install

# 下载 Docker 核心包（如果还没下载）
sudo dnf download docker-ce-3:20.10.24-3.el8 docker-ce-cli-20.10.24-3.el8 containerd.io --destdir=/tmp/docker-install

# 下载依赖包（从标准仓库获取非模块化版本）
sudo dnf download container-selinux fuse-overlayfs fuse3 fuse3-libs libslirp slirp4netns --destdir=/tmp/docker-install --nobest
```



如果 `dnf download` 也报模块化错误，直接用 `curl` 下载：

bash

```
cd /tmp/docker-install

# Docker 核心包（从阿里云镜像下载）
curl -O https://mirrors.aliyun.com/docker-ce/linux/centos/8/x86_64/stable/Packages/docker-ce-20.10.24-3.el8.x86_64.rpm
curl -O https://mirrors.aliyun.com/docker-ce/linux/centos/8/x86_64/stable/Packages/docker-ce-cli-20.10.24-3.el8.x86_64.rpm
curl -O https://mirrors.aliyun.com/docker-ce/linux/centos/8/x86_64/stable/Packages/containerd.io-1.6.32-3.1.el8.x86_64.rpm

# 依赖包（从 CentOS Vault 获取非模块化版本）
curl -O http://mirror.centos.org/centos/8/BaseOS/x86_64/os/Packages/container-selinux-2.205.0-3.el8.noarch.rpm
curl -O http://mirror.centos.org/centos/8/AppStream/x86_64/os/Packages/fuse-overlayfs-1.9-2.el8.x86_64.rpm
curl -O http://mirror.centos.org/centos/8/AppStream/x86_64/os/Packages/libslirp-4.4.0-1.el8.x86_64.rpm
curl -O http://mirror.centos.org/centos/8/AppStream/x86_64/os/Packages/slirp4netns-1.1.8-3.el8.x86_64.rpm
curl -O http://mirror.centos.org/centos/8/BaseOS/x86_64/os/Packages/fuse3-3.3.0-19.el8.x86_64.rpm
curl -O http://mirror.centos.org/centos/8/BaseOS/x86_64/os/Packages/fuse3-libs-3.3.0-19.el8.x86_64.rpm
```



------

#### 步骤 2：用 RPM 强制安装（忽略依赖）

**重要**：RPM 的 `--nodeps` 参数可以完全绕过依赖检查。

bash

```
# 先安装依赖包
sudo rpm -ivh --nodeps container-selinux-*.rpm fuse-overlayfs-*.rpm libslirp-*.rpm slirp4netns-*.rpm fuse3-*.rpm fuse3-libs-*.rpm

# 再安装 Docker 核心包
sudo rpm -ivh --nodeps containerd.io-*.rpm docker-ce-*.rpm docker-ce-cli-*.rpm
```



------

#### 步骤 3：修复依赖关系

强制安装后，DNF 可能会认为系统依赖关系损坏。我们需要手动标记这些包为"已安装"：

bash

```
# 让 DNF 重新建立 RPM 数据库的依赖关系
sudo dnf reinstall --nodeps container-selinux fuse-overlayfs libslirp slirp4netns fuse3 fuse3-libs
```



------

#### 步骤 4：启动 Docker 并验证

bash

```
# 启动 Docker
sudo systemctl start docker
sudo systemctl enable docker

# 验证
sudo docker --version
sudo docker run hello-world
```



开启数据包转发，否则无法远程访问处于启动状态的docker容器 
	          vim /usr/lib/sysctl.d/50-default.conf  或者    /etc/sysctl.conf 文件：
	          默认值为0，表示禁止数据包转发，1 表示允许   net.ipv4.ip_forward =1，

之后重启 systemctl restart network 后 ，验证 ： sysctl net.ipv4.ip_forward 

```tsx
net.ipv4.ip_forward = 1
net.ipv6.conf.all.forwarding = 1
```







### 远程管理docker

> 直接暴露Docker的2375端口存在严重风险，因为任何能连接到该端口的人，都能以`root`权限操控你的整个主机。因此，**强烈建议**不要在生产环境或公网中这样操作。下文会介绍相对安全的方法

#### 方案一：为Docker配置安全的TLS连接（推荐）

这是最安全可靠的方式，通过TLS（传输层安全协议）证书对通信进行加密和身份验证。配置完成后，默认端口是**2376**

**第一步：在Linux服务器上生成证书并修改配置**: 在Linux服务器上用OpenSSL生成证书

```cmd
#!/bin/bash
#1.1 创建证书存放目录
mkdir -p /etc/docker/certs
cd /etc/docker/certs

#1.2 生成 CA（证书颁发机构）私钥和证书
openssl genrsa -aes256 -out ca-key.pem 4096
     1.Enter pass phrase for ca-key.pem:   ← 在这里输入密码（不显示）
     2.Verifying - Enter pass phrase for ca-key.pem:  ← 再次输入确认
     如果你想让后续操作更自动化（不需要每次输入密码），可以去掉 -aes256 参数
# 生成CA证书（有效期10年）
openssl req -new -x509 -days 3650 -key ca-key.pem -sha256 -out ca.pem
     1. 依次按回车即可
     
执行第二条命令时，系统会提示你输入证书信息。其中"Common Name"可以填你的服务器IP或域名，其他字段可选填

#1.3 生成服务器私钥和证书签名请求
# 生成服务器私钥
openssl genrsa -out server-key.pem 4096

# 生成证书签名请求（CSR）
openssl req -subj "/CN=192.168.100.110" -sha256 -new -key server-key.pem -out server.csr
   重要：将 <你的服务器IP> 替换为你的实际IP地址。如果使用域名，这里填写域名。

#1.4 配置服务器证书的扩展属性
    创建一个extfile文件，指定服务器允许连接的IP地址：
# 将下面的IP替换为你的服务器IP
#echo subjectAltName = DNS:<你的域名>,IP:<你的服务器IP>,IP:127.0.0.1 >> extfile.cnf
#echo extendedKeyUsage = serverAuth >> extfile.cnf

如果只有IP没有域名，可以省略DNS部分：
echo subjectAltName = IP:<192.168.100.110>,IP:127.0.0.1 >> extfile.cnf


#1.5 生成服务器证书 输入密码

openssl x509 -req -days 3650 -sha256 -in server.csr -CA ca.pem -CAkey ca-key.pem -CAcreateserial -out server-cert.pem -extfile extfile.cnf

#1.6 生成客户端私钥和证书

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
# 此时你应有以下5个文件：ca.pem、ca-key.pem、server-cert.pem、server-key.pem、cert.pem、key.pem
```

````sh
#!/bin/bash

# =============================================
# Docker TLS 证书自动生成脚本
# 使用方法: ./generate-docker-certs.sh <服务器IP或域名>
# 示例: ./generate-docker-certs.sh 192.168.100.110
# =============================================

set -e  # 遇到错误立即退出

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查参数
if [ -z "$1" ]; then
    echo -e "${RED}错误: 请提供服务器IP或域名${NC}"
    echo "用法: $0 <服务器IP或域名>"
    echo "示例: $0 192.168.100.110"
    exit 1
fi

SERVER_ADDR=$1
CERT_DIR="/etc/docker/certs"

echo -e "${GREEN}开始生成 Docker TLS 证书...${NC}"
echo -e "${YELLOW}服务器地址: $SERVER_ADDR${NC}"
echo -e "${YELLOW}证书目录: $CERT_DIR${NC}"
echo ""

# =============================================
# 1.1 创建证书存放目录
# =============================================
echo -e "${GREEN}[1/7] 创建证书存放目录...${NC}"
mkdir -p $CERT_DIR
cd $CERT_DIR
echo -e "${GREEN}✓ 目录创建完成${NC}"
echo ""

# =============================================
# 1.2 生成 CA（证书颁发机构）私钥和证书
# =============================================
echo -e "${GREEN}[2/7] 生成 CA 私钥和证书...${NC}"

# 检查 CA 证书是否已存在，如果存在则询问是否覆盖
if [ -f "ca-key.pem" ] || [ -f "ca.pem" ]; then
    echo -e "${YELLOW}警告: CA 证书文件已存在${NC}"
    read -p "是否覆盖现有证书？(y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo -e "${RED}已取消操作${NC}"
        exit 1
    fi
fi

echo "生成 CA 私钥 (ca-key.pem)..."
# 如果需要自动化（无交互），可以移除 -aes256 参数，但会降低安全性
# 这里保留 -aes256，但会提示输入密码
openssl genrsa -aes256 -out ca-key.pem 4096

echo ""
echo "生成 CA 证书 (ca.pem)，有效期10年..."
# -batch 参数可以非交互式生成，但为了填写 Common Name，我们不加 -batch
# 如果希望完全自动化，可以使用 -subj 参数
openssl req -new -x509 -days 3650 -key ca-key.pem -sha256 -out ca.pem

echo -e "${GREEN}✓ CA 证书生成完成${NC}"
echo ""

# =============================================
# 1.3 生成服务器私钥和证书签名请求
# =============================================
echo -e "${GREEN}[3/7] 生成服务器私钥和证书签名请求...${NC}"

# 生成服务器私钥
echo "生成服务器私钥 (server-key.pem)..."
openssl genrsa -out server-key.pem 4096

# 生成证书签名请求（CSR）
echo "生成证书签名请求 (server.csr)..."
openssl req -subj "/CN=$SERVER_ADDR" -sha256 -new -key server-key.pem -out server.csr

echo -e "${GREEN}✓ 服务器证书请求生成完成${NC}"
echo ""

# =============================================
# 1.4 配置服务器证书的扩展属性
# =============================================
echo -e "${GREEN}[4/7] 配置服务器证书扩展属性...${NC}"

# 创建 extfile 配置文件
cat > extfile.cnf << EOF
subjectAltName = IP:$SERVER_ADDR,IP:127.0.0.1
extendedKeyUsage = serverAuth
EOF

# 如果输入的是域名，可以添加 DNS 支持
# 判断是否包含字母（简单判断是否为域名）
if [[ $SERVER_ADDR =~ [a-zA-Z] ]]; then
    echo "检测到域名格式，添加 DNS 支持..."
    # 备份原配置，替换为包含 DNS 的配置
    sed -i 's/subjectAltName = IP:'"$SERVER_ADDR"',IP:127.0.0.1/subjectAltName = DNS:'"$SERVER_ADDR"',IP:'"$SERVER_ADDR"',IP:127.0.0.1/' extfile.cnf
fi

echo "扩展配置内容:"
cat extfile.cnf
echo -e "${GREEN}✓ 扩展配置创建完成${NC}"
echo ""

# =============================================
# 1.5 生成服务器证书
# =============================================
echo -e "${GREEN}[5/7] 生成服务器证书...${NC}"
echo -e "${YELLOW}注意: 需要输入 CA 私钥密码 (刚才设置的密码)${NC}"

openssl x509 -req -days 3650 -sha256 -in server.csr \
    -CA ca.pem -CAkey ca-key.pem -CAcreateserial \
    -out server-cert.pem -extfile extfile.cnf

echo -e "${GREEN}✓ 服务器证书生成完成${NC}"
echo ""

# =============================================
# 1.6 生成客户端私钥和证书
# =============================================
echo -e "${GREEN}[6/7] 生成客户端私钥和证书...${NC}"

# 生成客户端私钥
echo "生成客户端私钥 (key.pem)..."
openssl genrsa -out key.pem 4096

# 生成客户端证书签名请求
echo "生成客户端证书签名请求 (client.csr)..."
openssl req -subj '/CN=client' -new -key key.pem -out client.csr

# 配置客户端证书扩展属性
echo "配置客户端证书扩展属性..."
echo extendedKeyUsage = clientAuth > extfile-client.cnf

# 生成客户端证书
echo "生成客户端证书 (cert.pem)..."
openssl x509 -req -days 3650 -sha256 -in client.csr \
    -CA ca.pem -CAkey ca-key.pem -CAcreateserial \
    -out cert.pem -extfile extfile-client.cnf

echo -e "${GREEN}✓ 客户端证书生成完成${NC}"
echo ""

# =============================================
# 1.7 设置正确的文件权限并清理临时文件
# =============================================
echo -e "${GREEN}[7/7] 设置文件权限并清理临时文件...${NC}"

# 设置正确权限（只有 root 可读写）
chmod 0400 ca-key.pem server-key.pem key.pem
chmod 0444 ca.pem server-cert.pem cert.pem

# 清理临时文件
rm -f server.csr client.csr extfile.cnf extfile-client.cnf ca.srl

# 列出生成的文件
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}✓ 所有证书生成完成！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${YELLOW}生成的文件列表:${NC}"
ls -la *.pem
echo ""
echo -e "${YELLOW}证书文件说明:${NC}"
echo "  ca.pem          - CA 证书（客户端和服务端都需要）"
echo "  ca-key.pem      - CA 私钥（务必妥善保管）"
echo "  server-cert.pem - 服务端证书"
echo "  server-key.pem  - 服务端私钥"
echo "  cert.pem        - 客户端证书"
echo "  key.pem         - 客户端私钥"
echo ""
echo -e "${GREEN}下一步:${NC}"
echo "1. 配置 Docker 使用 TLS:"
echo "   sudo vim /etc/docker/daemon.json"
echo "   {"
echo "     \"hosts\": [\"tcp://0.0.0.0:2376\", \"unix:///var/run/docker.sock\"],"
echo "     \"tls\": true,"
echo "     \"tlscert\": \"/etc/docker/certs/server-cert.pem\","
echo "     \"tlskey\": \"/etc/docker/certs/server-key.pem\","
echo "     \"tlscacert\": \"/etc/docker/certs/ca.pem\""
echo "   }"
echo ""
echo "2. 重启 Docker:"
echo "   sudo systemctl restart docker"
echo ""
echo "3. 客户端连接测试:"
echo "   docker --tlsverify --tlscacert=$CERT_DIR/ca.pem \\"
echo "          --tlscert=$CERT_DIR/cert.pem \\"
echo "          --tlskey=$CERT_DIR/key.pem \\"
echo "          -H tcp://$SERVER_ADDR:2376 version"
````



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



### 客户端连接配置

````cmd
3.1 将证书复制到客户端
将服务器上的三个证书文件安全地复制到你的客户端电脑：
ca.pem
cert.pem
key.pem

# 在客户端电脑执行（将<用户名>和<服务器IP>替换为实际值） 建议保存在~/.docker/目录下。
scp root@192.168.100.110:/etc/docker/certs/{ca.pem,cert.pem,key.pem} C:/Users/yangkaihu/.docker/

````

**第二步：配置防火墙，允许2376端口的访问**

需要确保服务器的防火墙允许外部访问2376端口

```cmd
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
    -H tcp://<192.168.100.110>:2376 version
```

# Linux  

## 安装 RockyCentos 8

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



## rockyCentos 8 基本配置脚本

```shell
#!/bin/bash

set -euo pipefail

# ========== 1. 备份原有 yum 源 ==========
echo "配置原有 yum 源"

if [ -d /etc/yum.repos.d ]; then
    # 避免重复嵌套
    sudo rm -rf /etc/yum.repos.d.backup
    sudo cp -r /etc/yum.repos.d /etc/yum.repos.d.backup
    echo "已备份到 /etc/yum.repos.d.backup"
fi

# ========== 2. 替换 Rocky Linux 官方源为阿里云 ==========
echo "替换 Rocky Linux 官方源为阿里云镜像"

sudo sed -e 's|^mirrorlist=|#mirrorlist=|g' \
         -e 's|^#baseurl=http://dl.rockylinux.org/$contentdir|baseurl=https://mirrors.aliyun.com/rockylinux|g' \
         -i.bak \
         /etc/yum.repos.d/[Rr]ocky*.repo

echo "清理并重建缓存"
sudo dnf clean all
sudo dnf makecache

# ========== 3. 验证是否生效 ==========
echo "验证是否生效"
sudo dnf repolist

# ========== 4. 配置 EPEL 扩展源 ==========
if [ -f /etc/yum.repos.d/epel.repo ]; then
    echo "已存在 epel.repo"
else
    sudo dnf install -y epel-release
fi

# 注释 metalink，启用阿里云 baseurl
sudo sed -i \
    -e 's|^metalink=|#metalink=|g' \
    -e 's|^#baseurl=https://download.example/pub/epel|baseurl=https://mirrors.aliyun.com/epel|g' \
    /etc/yum.repos.d/epel.repo

echo "清理并重建缓存"
sudo dnf clean all
sudo dnf makecache

# ========== 5. 安装 32 位 glibc ==========
sudo dnf -y install glibc.i686

# ========== 6. 关闭 SELinux ==========
sudo sed -i 's/^SELINUX=enforcing/SELINUX=disabled/' /etc/selinux/config
# 临时关闭当前会话的 SELinux（可选）
sudo setenforce 0 || true

echo "全部完成，SELinux 配置需重启后生效"

#===================== 安装python3 =====================

sudo dnf update -y
sudo dnf install python3 -y
sudo dnf install python3-pip -y

echo "验证是否安装成功"
python3 -V

sudo alternatives --set python /usr/bin/python3
































































```



## 防火墙

> Linux防火墙类型主要有iptables和firewalld两种
>
> - iptables是一种静态防火墙，早期在Linux系统中广泛使用，其配置文件位于/etc/sysconfig/iptables中。
> - 而firewalld则是一种动态防火墙，目前已经取代了iptables，配置文件位于/usr/lib/firewalld和/etc/firewalld中

1. systemctl start  /disable/enable /status  firewalld
2. 命令刷新虚拟防火墙:   firewall-cmd --reload 
3. 查看当前防火墙规则：   firewall-cmd --list-all 、查看已经开发的端口   Firewall-cmd --list-ports 
4. 配置端口的入站连接：firewall-cmd --zone=public  --add/--remove-port=<端口号>/tcp  --permanent
5. 允许特定IP地址范围的入站连接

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

## 环境开发配置

1. 接着进行一个个删除包，输入：rpm -e --nodeps +包名
2. 最后再次：rpm -qa | grep java检查是否删除完即可去[oraclejdk](https://www.oracle.com/java/technologies/downloads/#java8) 官网下载  
3. 配置环境变量： 用vim /etc/profile进入编辑状态，加入下边这段配置
4. 重新加载配置，输入：source /etc/profile

```sh
export JAVA_HOME=/opt/devtools/jdk1.8.0_341

export PATH=$JAVA_HOME/bin:$PATH
export CLASSPATH=.:$JAVA_HOME/lib/dt.jar:$JAVA_HOME/lib/tools.jar
```

或者 直接下载： yum install -y java-21-openjdk-devel



端口转发

1. VMware NAT 端口映射 (适用于宿主机有公网IP)

2. **打开设置**：在 VMware Workstation 中，点击“编辑” -> “虚拟网络编辑器”。
3. **选择NAT模式**：选中 VMnet8 (NAT模式)，点击“NAT设置”。
4. **添加映射**：点击“添加”，配置端口转发规则：
   - **主机端口**：外网访问的端口（如 `8080`）。
   - **虚拟机IP**：VM内部IP（如 `192.168.138.128`）。
   - **虚拟机端口**：服务实际端口（如 `80`）。
5. **开放防火墙**：在宿主机“Windows防火墙”的“入站规则”中添加新规则，允许刚才设置的端口通过。 



## 时间同步

```sh
# 1. 备份原配置文件（以防万一）
sudo cp /etc/chrony.conf /etc/chrony.conf.bak

# 2. 写入新配置
sudo tee /etc/chrony.conf > /dev/null <<'EOF'
# 使用阿里云 NTP 服务器（国内访问速度快，稳定性高）
server ntp.aliyun.com iburst
server ntp1.aliyun.com iburst
server ntp2.aliyun.com iburst
server ntp3.aliyun.com iburst
server ntp4.aliyun.com iburst
server ntp5.aliyun.com iburst
server ntp6.aliyun.com iburst
server ntp7.aliyun.com iburst

# 记录时钟漂移数据，用于长期调整
driftfile /var/lib/chrony/drift

# 如果系统时钟偏移超过 1 秒，在前 3 次更新时直接步进（跳过缓慢调整）
makestep 1.0 3

# 将系统时间定期同步到硬件时钟（RTC），防止重启后时间回退
rtcsync

# 启用硬件时间戳（提升同步精度，如果硬件支持）
hwtimestamp *

# 日志记录目录
logdir /var/log/chrony

# 指定 NTP 认证密钥文件
keyfile /etc/chrony.keys

# 从系统时区数据库获取闰秒信息
leapsectz right/UTC

# 日志记录内容（取消注释可开启详细日志）
# log measurements statistics tracking

# 如果网络中断，仍然以最后一次同步的时间为准提供服务（默认为禁用）
# local stratum 10
EOF

# 3. 重启 chrony 服务
sudo systemctl restart chronyd

# 4. 启用开机自启（如果尚未启用）
sudo systemctl enable chronyd

# 5. 立即强制同步（快速校准时间）
sudo chronyc -a makestep

# 6. 查看同步状态
chronyc sources -v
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



### 查看分支树结构

查看分支树结构：git log –graph  ,  也可以给他设置别名，一劳永逸：

-  git config --global alias.tree-full "log --graph --all --pretty=format:'%h %ad %s (%an) %d' --date=short"
-  or  git log --graph --pretty=format:'%C(yellow)%h%Creset %s %Cgreen(%cr)%Creset %C(blue)<%an>%Creset %C(red)%d%Creset' --all
-  或   git config --global alias.tree "log --graph --all --oneline --decorate"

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

2. 如果想把修改的带到新分支：

     - 使用 stash 再 apply

       - ```cmd
         git stash
         git checkout newFile
         git stash pop
         ```


### 合并分支

根提供的 Git 历史，当前状态如下：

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

```
git clone -b release-rocketmq-console-1.0.0 --depth 1 https://github.com/apache/rocketmq-externals.git
```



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
   - **Remote storage**:   http://maven.aliyun.com/nexus/content/groups/public/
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
            <url>http://ip:port/repository/netcoding-x</url>
        </repository>
        <snapshotRepository>
            <id>nexus-snapshots</id>
            <name>Snapshots Repository</name>
            <url>http://ip:port/repository/maven-snapshots</url>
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
>  Maven 依赖由三个坐标（GAV）唯一定位：`groupId`、`artifactId` 和 `version`。这个信息就在你**上传时使用的 `pom.xml`** 文件中。请打开这个文件，找到 `<project>` 标签下的这三个属性：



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
        <url>http://ip:port/repository/maven-public/</url>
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
        <url>http://ip:port/repository/maven-public/</url>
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

2. **重新打包**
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

3. **重新上传到 Nexus**
   把新打的包上传到 `netcoding-x` 仓库，**记得升级版本号**（比如改成 `1.1.1`），用新坐标重新引入。

4. **在你的业务项目中更新依赖**
   把版本号改成新的，重新刷新 Maven。

流程步骤： 

1. **下载依赖**：客户端请求私服 → 私服有则直接返回 → 没有则从远程仓库下载并缓存
2. **部署构件**：客户端执行 `mvn deploy` → 上传到私服的宿主仓库
3. **团队共享**：其他开发者从同一私服拉取，实现局域网加速

搭建完成后，你的项目就成为了一个 Maven 仓库地址，团队成员只需在 `pom.xml` 中配置依赖即可使用。

如果需要进一步了解 Nexus 的权限管理、LDAP 集成或备份策略，请告诉我！











# Node配置和安装

官方人员意识到这一点，将 Npm 安装集成到了 Node，也就是说现在你只需要安装一个 Node，就同时安装了 Npm。

## 下载[NVM](https://nvm.uihtm.com/)  or  [地址1](https://github.com/coreybutler/nvm-windows/releases)

> 下载nvm包管理器: [点击下载](https://github.com/coreybutler/nvm-windows/releases); 并自定义目录下安装，在nvm 目录下 setting.text 文件加入淘宝镜像：

```markdown
 nvm  node_mirror  https://npmmirror.com/mirrors/node/  
 nvm npm_mirror  https://npmmirror.com/mirrors/npm/ 
```

[NPM 介绍](https://dkvirus.gitbooks.io/-npm/content/chapter1.html)    [NPM 版本](https://www.npmjs.com/package/npm?activeTab=versions)   [华为开源镜像库](https://mirrors.huaweicloud.com/home)

## 设置registry地址

> registry = "http://registry.npmmirror.com/"  ||  npm config set registry http://registry.npmmirror.com/

一般情况，安装npm 时，默认会 在C:\Users\yang目录下生成一个.npmrc  文件，该文件便是 npm  的 镜像文件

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
	§ npm config set prefix "D:\nvm4w\nodejs\node_global"
	§ npm config set cache "D:\nvm4w\nodejs\node_cache"
  可以使用npm config  get 或者 npm config list   或者 npm config get registry  查看是否设置成功
```

		测试： 输入npm install express -g

## nvm 常用指令

```shell
$ nvm version         // 查看nvm版本
$ nvm install 4.6.2   // 安装node4.6.2版本（附带安装npm）
$ nvm uninstall 4.6.2 // 卸载node4.6.2版本
$ nvm list            // 查看node版本
$ nvm use 4.6.2       // 将node版本切换到4.6.2版本
$ nvm root　　　　     // 查看nvm安装路径 
$ nvm install latest  //下载最新的node版本和与之对应的npm版本
$ nvm list available // 显示所有可以下载的版本
```

## pip 

安装 python : https://www.python.org/downloads/

配置环境加速器

```cmd
pip config set global.index-url https://pypi.mirrors.ustc.edu.cn/simple/   or   https://mirrors.aliyun.com/pypi/simple/
```



这条命令会安装 Jupyter Notebook 及其所有依赖项。如果下载速度慢，可以临时指定国内镜像源来加速： 

```
python -m pip install jupyter
or
python -m pip install jupyter -i https://pypi.tuna.tsinghua.edu.cn/simple

验证： jupyter notebook
```

Anaconda 如何安装 ： https://www.anaconda.com/download   or  https://repo.anaconda.com/archive/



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



























































































#### 

























































