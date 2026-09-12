# kakfa

>  作为经典分布式订阅发布的消息传输中间件，kakfa 在实施**数据处理**，**消息队列** 、**流处理** 等领域具备广泛的应用场景，由于具备 **高性能** 、**高可靠**、**高吞吐** 

- UI for  kakfa : 8080
- prometheus L 9090
- grafana: 3000

```sh
# 1. 创建目录（只需要目录，不需要文件）
mkdir -p kafka1-data kafka1-logs
mkdir -p kafka2-data kafka2-logs
mkdir -p kafka3-data kafka3-logs
mkdir -p zookeeper1-data zookeeper2-data zookeeper3-data

# 2. 设置目录权限（让容器有写入权限）
chmod 777 kafka*-data kafka*-logs zookeeper*-data


kafkaHome/
├── kafka1-data/          # kafka1 的数据目录（包含消息日志）
├── kafka1-logs/          # kafka1 的服务运行日志（server.log 等）
├── kafka2-data/          # kafka2 的数据目录
├── kafka2-logs/          # kafka2 的服务运行日志
├── kafka3-data/          # kafka3 的数据目录
├── kafka3-logs/          # kafka3 的服务运行日志
├── zookeeper1-data/      # zookeeper1 数据目录
├── zookeeper2-data/      # zookeeper2 数据目录
├── zookeeper3-data/      # zookeeper3 数据目录
├── jmx-exporter/         # JMX 配置文件
├──    efak-data/            # EFAK 数据（如使用）
|——    zookeeper.yml        # zookeeper 配置文件
└── docker-compose.yml
├── prometheus.yml        # Prometheus 配置
```



```shell

ls -la /root/kafkaHome/jmx-exporter/
jmx_prometheus_javaagent-0.20.0.jar
kafka.yml
zookeeper.yml

cd /root/kafkaHome/jmx-exporter

# 1. 下载 JMX Exporter 
wget https://repo1.maven.org/maven2/io/prometheus/jmx/jmx_prometheus_javaagent/0.20.0/jmx_prometheus_javaagent-0.20.0.jar

# 重命名
mv jmx_prometheus_javaagent-0.20.0.jar jmx_prometheus_javaagent.jar


# 2. 创建 Kafka 的 JMX 配置（如果不存在）
cat > kafka.yml << 'EOF'
---
rules:
  - pattern: kafka.server<type=BrokerTopicMetrics, name=(.+)><>(Count|OneMinuteRate|MeanRate)
    name: kafka_server_BrokerTopicMetrics_$1_$2
  - pattern: kafka.controller<type=KafkaController, name=(.+)><>(Value)
    name: kafka_controller_KafkaController_$1_$2
EOF

# 3. 创建 Zookeeper 的 JMX 配置（如果不存在）
cat > zookeeper.yml << 'EOF'
---
rules:
  - pattern: "org.apache.ZooKeeperService<name0=StandaloneServer><>(NumAliveConnections|OutstandingRequests)"
    name: "zookeeper_$1"
EOF

cat > prometheus.yml << 'EOF'
scrape_configs:
  - job_name: 'kafka'
    static_configs:
      - targets: ['kafka1:9101', 'kafka2:9101', 'kafka3:9101']
  - job_name: 'zookeeper'
    static_configs:
      - targets: ['zookeeper1:9102', 'zookeeper2:9102', 'zookeeper3:9102']
EOF
```

```tsxt

# 先拉取镜像（这个镜像在 Docker Hub 上存在且稳定）
docker pull provectuslabs/kafka-ui:latest

# 4. 返回上级目录并重启
cd /root/kafkaHome
docker-compose down
docker-compose up -d

# 5. 等待几秒后检查状态
sleep 10
docker-compose ps


# 启动所有服务
docker-compose up -d

# 查看 Kafka UI 的启动日志
docker-compose logs -f kafka-ui
```

cd /root/kafkaHome

````yml
cat > docker-compose.yml << 'EOF'
# 自定义网络，方便容器间通信
networks:
  kafka-net:
    driver: bridge

services:
  # ===================== Zookeeper 集群 =====================
  zookeeper1:
    image: confluentinc/cp-zookeeper:7.4.0
    container_name: zookeeper1
    hostname: zookeeper1
    restart: always
    networks:
      - kafka-net
    ports:
      - "2181:2181"
      - "9102:9102"
    environment:
      ZOOKEEPER_CLIENT_PORT: 2181
      ZOOKEEPER_SERVER_ID: 1
      ZOOKEEPER_SERVERS: "zookeeper1:2888:3888;zookeeper2:2888:3888;zookeeper3:2888:3888"
      TZ: Asia/Shanghai
      KAFKA_OPTS: "-javaagent:/usr/share/jmx-exporter/jmx_prometheus_javaagent.jar=9102:/usr/share/jmx-exporter/zookeeper.yml"
    volumes:
      - ./jmx-exporter:/usr/share/jmx-exporter
      - /etc/localtime:/etc/localtime:ro
      - ./zookeeper1-data:/var/lib/zookeeper/data

  zookeeper2:
    image: confluentinc/cp-zookeeper:7.4.0
    container_name: zookeeper2
    hostname: zookeeper2
    restart: always
    networks:
      - kafka-net
    ports:
      - "2182:2181"
      - "9103:9102"
    environment:
      ZOOKEEPER_CLIENT_PORT: 2181
      ZOOKEEPER_SERVER_ID: 2
      ZOOKEEPER_SERVERS: "zookeeper1:2888:3888;zookeeper2:2888:3888;zookeeper3:2888:3888"
      TZ: Asia/Shanghai
      KAFKA_OPTS: "-javaagent:/usr/share/jmx-exporter/jmx_prometheus_javaagent.jar=9102:/usr/share/jmx-exporter/zookeeper.yml"
    volumes:
      - ./jmx-exporter:/usr/share/jmx-exporter
      - /etc/localtime:/etc/localtime:ro
      - ./zookeeper2-data:/var/lib/zookeeper/data

  zookeeper3:
    image: confluentinc/cp-zookeeper:7.4.0
    container_name: zookeeper3
    hostname: zookeeper3
    restart: always
    networks:
      - kafka-net
    ports:
      - "2183:2181"
      - "9104:9102"
    environment:
      ZOOKEEPER_CLIENT_PORT: 2181
      ZOOKEEPER_SERVER_ID: 3
      ZOOKEEPER_SERVERS: "zookeeper1:2888:3888;zookeeper2:2888:3888;zookeeper3:2888:3888"
      TZ: Asia/Shanghai
      KAFKA_OPTS: "-javaagent:/usr/share/jmx-exporter/jmx_prometheus_javaagent.jar=9102:/usr/share/jmx-exporter/zookeeper.yml"
    volumes:
      - ./jmx-exporter:/usr/share/jmx-exporter
      - /etc/localtime:/etc/localtime:ro
      - ./zookeeper3-data:/var/lib/zookeeper/data

  # ===================== Kafka Broker 集群 =====================
  kafka1:
    image: confluentinc/cp-kafka:7.4.0
    container_name: kafka1
    hostname: kafka1
    restart: always
    networks:
      - kafka-net
    depends_on:
      - zookeeper1
      - zookeeper2
      - zookeeper3
    ports:
      - "9092:9092"
      - "9101:9101"
    environment:
      KAFKA_BROKER_ID: 1
      KAFKA_ZOOKEEPER_CONNECT: "zookeeper1:2181,zookeeper2:2181,zookeeper3:2181"
      KAFKA_ADVERTISED_LISTENERS: "PLAINTEXT://kafka1:9092"
      KAFKA_LISTENERS: "PLAINTEXT://0.0.0.0:9092"
      KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: 3
      KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR: 3
      KAFKA_TRANSACTION_STATE_LOG_MIN_ISR: 2
      TZ: Asia/Shanghai
      KAFKA_OPTS: "-javaagent:/usr/share/jmx-exporter/jmx_prometheus_javaagent.jar=9101:/usr/share/jmx-exporter/kafka.yml"
      KAFKA_LOG_DIRS: "/var/lib/kafka/data"
    volumes:
      - ./jmx-exporter:/usr/share/jmx-exporter
      - /etc/localtime:/etc/localtime:ro
      - ./kafka1-data:/var/lib/kafka/data
      - ./kafka1-logs:/opt/kafka/logs

  kafka2:
    image: confluentinc/cp-kafka:7.4.0
    container_name: kafka2
    hostname: kafka2
    restart: always
    networks:
      - kafka-net
    depends_on:
      - zookeeper1
      - zookeeper2
      - zookeeper3
    ports:
      - "9093:9092"
      - "9105:9101"
    environment:
      KAFKA_BROKER_ID: 2
      KAFKA_ZOOKEEPER_CONNECT: "zookeeper1:2181,zookeeper2:2181,zookeeper3:2181"
      KAFKA_ADVERTISED_LISTENERS: "PLAINTEXT://kafka2:9092"
      KAFKA_LISTENERS: "PLAINTEXT://0.0.0.0:9092"
      KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: 3
      KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR: 3
      KAFKA_TRANSACTION_STATE_LOG_MIN_ISR: 2
      TZ: Asia/Shanghai
      KAFKA_OPTS: "-javaagent:/usr/share/jmx-exporter/jmx_prometheus_javaagent.jar=9101:/usr/share/jmx-exporter/kafka.yml"
      KAFKA_LOG_DIRS: "/var/lib/kafka/data"
    volumes:
      - ./jmx-exporter:/usr/share/jmx-exporter
      - /etc/localtime:/etc/localtime:ro
      - ./kafka2-data:/var/lib/kafka/data
      - ./kafka2-logs:/opt/kafka/logs

  kafka3:
    image: confluentinc/cp-kafka:7.4.0
    container_name: kafka3
    hostname: kafka3
    restart: always
    networks:
      - kafka-net
    depends_on:
      - zookeeper1
      - zookeeper2
      - zookeeper3
    ports:
      - "9094:9092"
      - "9106:9101"
    environment:
      KAFKA_BROKER_ID: 3
      KAFKA_ZOOKEEPER_CONNECT: "zookeeper1:2181,zookeeper2:2181,zookeeper3:2181"
      KAFKA_ADVERTISED_LISTENERS: "PLAINTEXT://kafka3:9092"
      KAFKA_LISTENERS: "PLAINTEXT://0.0.0.0:9092"
      KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: 3
      KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR: 3
      KAFKA_TRANSACTION_STATE_LOG_MIN_ISR: 2
      TZ: Asia/Shanghai
      KAFKA_OPTS: "-javaagent:/usr/share/jmx-exporter/jmx_prometheus_javaagent.jar=9101:/usr/share/jmx-exporter/kafka.yml"
      KAFKA_LOG_DIRS: "/var/lib/kafka/data"
    volumes:
      - ./jmx-exporter:/usr/share/jmx-exporter
      - /etc/localtime:/etc/localtime:ro
      - ./kafka3-data:/var/lib/kafka/data
      - ./kafka3-logs:/opt/kafka/logs

  # ===================== Prometheus =====================
  prometheus:
    image: prom/prometheus:latest
    container_name: prometheus
    restart: always
    networks:
      - kafka-net
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus-data:/prometheus
      - /etc/localtime:/etc/localtime:ro
    environment:
      TZ: Asia/Shanghai
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'

  # ===================== Grafana =====================
  grafana:
    image: grafana/grafana:latest
    container_name: grafana
    restart: always
    networks:
      - kafka-net
    ports:
      - "3000:3000"
    volumes:
      - grafana-data:/var/lib/grafana
      - /etc/localtime:/etc/localtime:ro
    environment:
      TZ: Asia/Shanghai

  # ===================== Kafka UI =====================
  kafka-ui:
    image: provectuslabs/kafka-ui:latest
    container_name: kafka-ui
    restart: always
    networks:
      - kafka-net
    ports:
      - "8080:8080"
    environment:
      KAFKA_CLUSTERS_0_NAME: "kafka-cluster"
      KAFKA_CLUSTERS_0_BOOTSTRAPSERVERS: "kafka1:9092,kafka2:9092,kafka3:9092"
      KAFKA_CLUSTERS_0_ZOOKEEPER: "zookeeper1:2181,zookeeper2:2181,zookeeper3:2181"
      TZ: Asia/Shanghai
    volumes:
      - /etc/localtime:/etc/localtime:ro

volumes:
  prometheus-data:
    driver: local
  grafana-data:
    driver: local
EOF
````







# rocketmq

------

###  一键部署脚本

单机部署时，无法真正做到物理上的高可用，但可以：

1. **启动 2 个 NameServer**（进程级高可用，防止单点故障）
2. **部署 1 主 1 从**（数据冗余，防止磁盘损坏导致数据丢失）
3. **完整的监控体系**（Grafana + Prometheus）：

rocketmq.start.sh

```shell
#!/bin/bash

# ============================================
# RocketMQ + Prometheus + Grafana + Loki + Alloy
# 一键部署脚本（智能清理 + 健康检查 + 失败重试）
# ============================================

set -e

PROJECT_DIR="/root/rocketmq-docker"
HOST_IP="192.168.100.110"
APP_PORT="4567"
APP_LOG_DIR="/root/rocketmq-docker/logs/myapp/"

# 是否强制全量重建（1=全部清理后重建，0=智能增量部署）
FORCE_RECREATE="${FORCE_RECREATE:-0}"

# ============================================
# 容器 / 镜像清单
# ============================================
CONTAINERS=(
  rmq-namesrv1
  rmq-namesrv2
  rmq-broker-master
  rmq-broker-slave
  rmq-dashboard
  rmq-exporter
  rmq-prometheus
  rmq-grafana
  rmq-loki
  rmq-alloy
)

IMAGES=(
  apache/rocketmq:4.9.7
  styletang/rocketmq-console-ng:latest
  apache/rocketmq-exporter:latest
  prom/prometheus:latest
  grafana/grafana:latest
  grafana/loki:latest
  grafana/alloy:latest
)

# ============================================
# 工具函数
# ============================================
# 获取容器状态（不存在返回 not_found，其它返回 docker 的 State：running/exited/restarting/created/paused）
get_container_state() {
    local name="$1"
    local state
    state=$(docker inspect -f '{{.State.Status}}' "${name}" 2>/dev/null || echo "not_found")
    echo "${state}"
}

# 判断容器是否为「健康运行中」（状态 running 且未处于 Restarting）
is_container_running() {
    local name="$1"
    local state
    state=$(get_container_state "${name}")
    [ "${state}" = "running" ]
}

# 判断容器是否为「异常状态」（存在但非 running）
is_container_unhealthy() {
    local name="$1"
    local state
    state=$(get_container_state "${name}")
    [ "${state}" != "not_found" ] && [ "${state}" != "running" ]
}

# ============================================
# 0. 智能环境清理
# ============================================
echo "=========================================="
echo "步骤 0: 智能检查容器状态并清理"
echo "=========================================="

RUNNING_CONTAINERS=()
UNHEALTHY_CONTAINERS=()
MISSING_CONTAINERS=()

for cname in "${CONTAINERS[@]}"; do
    state=$(get_container_state "${cname}")
    case "${state}" in
        running)
            echo ">>> [${cname}] 状态: running  → 已运行，保留（跳过清理）"
            RUNNING_CONTAINERS+=("${cname}")
            ;;
        not_found)
            echo ">>> [${cname}] 状态: 不存在   → 待创建"
            MISSING_CONTAINERS+=("${cname}")
            ;;
        *)
            echo ">>> [${cname}] 状态: ${state}  → 异常，准备重建"
            UNHEALTHY_CONTAINERS+=("${cname}")
            ;;
    esac
done

echo ""

# 若开启强制重建，则把运行中的也视作异常
if [ "${FORCE_RECREATE}" = "1" ]; then
    echo "⚠️  FORCE_RECREATE=1，所有容器将被清理重建。"
    UNHEALTHY_CONTAINERS=("${CONTAINERS[@]}")
    RUNNING_CONTAINERS=()
fi

# ---------- 停止并删除「异常」容器 ----------
if [ ${#UNHEALTHY_CONTAINERS[@]} -gt 0 ]; then
    echo "---- 清理异常/需重建容器 ----"
    for cname in "${UNHEALTHY_CONTAINERS[@]}"; do
        echo ">>> 停止并删除容器 [${cname}] ..."
        docker stop "${cname}" >/dev/null 2>&1 || true
        docker rm -f "${cname}" >/dev/null 2>&1 || true
        echo "    [${cname}] 已清理。"
    done
else
    echo "---- 没有需要清理的异常容器 ----"
fi

echo ""

# ---------- 删除「未被任何容器使用」的镜像 ----------
echo "---- 检查镜像占用情况 ----"
for img in "${IMAGES[@]}"; do
    if docker images --format '{{.Repository}}:{{.Tag}}' | grep -qx "${img}"; then
        # 检查是否有容器（含已停止）在使用该镜像
        in_use=$(docker ps -a --filter "ancestor=${img}" --format '{{.Names}}' | head -n1)
        if [ -n "${in_use}" ]; then
            echo ">>> 镜像 [${img}] 仍被容器 [${in_use}] 使用，保留。"
        else
            echo ">>> 镜像 [${img}] 无容器使用，删除..."
            docker rmi -f "${img}" >/dev/null 2>&1 || true
        fi
    else
        echo ">>> 镜像 [${img}] 不存在，跳过。"
    fi
done

echo ">>> 清理悬空镜像（dangling）..."
docker image prune -f >/dev/null 2>&1 || true

echo "环境检查/清理完成。"
echo ""

# ============================================
# 1. 创建目录
# ============================================
mkdir -p ${PROJECT_DIR}
cd ${PROJECT_DIR}

mkdir -p conf
mkdir -p data/broker-master/{logs,store}
mkdir -p data/broker-slave/{logs,store}
mkdir -p data/prometheus
mkdir -p data/grafana
mkdir -p data/loki
mkdir -p logs/rocketmq
mkdir -p ${APP_LOG_DIR}

# ============================================
# 2. 设置目录权限
# ============================================
chown -R 3000:3000 data/broker-master data/broker-slave 2>/dev/null || true
chown -R 65534:65534 data/prometheus 2>/dev/null || true
chown -R 472:472 data/grafana 2>/dev/null || true
chown -R 10001:10001 data/loki 2>/dev/null || true
chmod -R 755 logs 2>/dev/null || true
chmod -R 755 ${APP_LOG_DIR} 2>/dev/null || true

# ============================================
# 3. 生成 broker-master.conf
# ============================================
tee ${PROJECT_DIR}/conf/broker-master.conf << 'EOF'
brokerClusterName = DefaultCluster
brokerName = broker-master
brokerId = 0
deleteWhen = 04
fileReservedTime = 48
brokerRole = ASYNC_MASTER
flushDiskType = ASYNC_FLUSH
brokerIP1 = 192.168.100.110
listenPort = 10911
autoCreateTopicEnable = true
autoCreateSubscriptionGroup = true
storePathRootDir = /home/rocketmq/store
namesrvAddr = rmq-namesrv1:9876;rmq-namesrv2:9876
EOF

# ============================================
# 4. 生成 broker-slave.conf
# ============================================
tee ${PROJECT_DIR}/conf/broker-slave.conf << 'EOF'
brokerClusterName = DefaultCluster
brokerName = broker-slave
brokerId = 1
deleteWhen = 04
fileReservedTime = 48
brokerRole = SLAVE
flushDiskType = ASYNC_FLUSH
brokerIP1 = 192.168.100.110
listenPort = 10912
autoCreateTopicEnable = true
autoCreateSubscriptionGroup = true
storePathRootDir = /home/rocketmq/store
namesrvAddr = rmq-namesrv1:9876;rmq-namesrv2:9876
EOF

# ============================================
# 5. 生成 prometheus.yml
# ============================================
tee ${PROJECT_DIR}/conf/prometheus.yml << 'EOF'
global:
  scrape_interval: 15s
  evaluation_interval: 15s
  external_labels:
    env: 'production'
    cluster: 'rocketmq-cluster'

scrape_configs:
  - job_name: 'rocketmq'
    scrape_interval: 15s
    metrics_path: '/metrics'
    static_configs:
      - targets: ['192.168.100.110:5557']
        labels:
          component: 'rocketmq'
          cluster: 'production'

  - job_name: 'spring-boot-app'
    scrape_interval: 15s
    metrics_path: '/actuator/prometheus'
    static_configs:
      - targets: ['192.168.100.110:4567']
        labels:
          component: 'application'
          app: 'rocketmq-producer'
          cluster: 'production'
EOF

# ============================================
# 6. 生成 loki-config.yml
# ============================================
tee ${PROJECT_DIR}/conf/loki-config.yml << 'EOF'
auth_enabled: false

server:
  http_listen_port: 3100
  grpc_listen_port: 9096

common:
  path_prefix: /loki
  storage:
    filesystem:
      chunks_directory: /loki/chunks
      rules_directory: /loki/rules
  replication_factor: 1
  ring:
    instance_addr: 127.0.0.1
    kvstore:
      store: inmemory

schema_config:
  configs:
    - from: 2024-01-01
      store: tsdb
      object_store: filesystem
      schema: v13
      index:
        prefix: index_
        period: 24h

limits_config:
  allow_structured_metadata: true
  retention_period: 168h

compactor:
  working_directory: /loki/compactor
  retention_enabled: true
  delete_request_store: filesystem
EOF

# ============================================
# 7. 生成 config.alloy
# ============================================
tee ${PROJECT_DIR}/conf/config.alloy << 'EOF'
// ============================================
// 采集 Spring Boot 应用日志
// ============================================
loki.source.file "myapp" {
  targets = [
    {__path__ = "/var/log/myapp/*.log"},
    {__path__ = "/var/log/myapp/*/*.log"},
  ]
  forward_to = [loki.write.default.receiver]

  file_match {
    enabled     = true
    sync_period = "10s"
  }
}

// ============================================
// 采集 RocketMQ Broker 日志
// ============================================
loki.source.file "rocketmq" {
  targets = [
    {__path__ = "/var/log/rocketmq/*.log"},
    {__path__ = "/var/log/rocketmq/*/*.log"},
  ]
  forward_to = [loki.write.default.receiver]

  file_match {
    enabled     = true
    sync_period = "10s"
  }
}

// ============================================
// 写入 Loki
// ============================================
loki.write "default" {
  endpoint {
    url = "http://rmq-loki:3100/loki/api/v1/push"
  }
}
EOF

# ============================================
# 8. 生成 docker-compose.yml
# ============================================
tee ${PROJECT_DIR}/docker-compose.yml << EOF
version: '3.8'

networks:
  rocketmq-net:
    driver: bridge

services:

  rmq-namesrv1:
    image: apache/rocketmq:4.9.7
    container_name: rmq-namesrv1
    ports:
      - "9876:9876"
    networks:
      - rocketmq-net
    environment:
      - JAVA_OPT_EXT=-Xms256m -Xmx256m
      - TZ=Asia/Shanghai
    command: sh mqnamesrv
    restart: always

  rmq-namesrv2:
    image: apache/rocketmq:4.9.7
    container_name: rmq-namesrv2
    ports:
      - "9877:9876"
    networks:
      - rocketmq-net
    environment:
      - JAVA_OPT_EXT=-Xms256m -Xmx256m
      - TZ=Asia/Shanghai
    command: sh mqnamesrv
    restart: always

  rmq-broker-master:
    image: apache/rocketmq:4.9.7
    container_name: rmq-broker-master
    ports:
      - "10911:10911"
      - "10909:10909"
      - "10910:10910"
    networks:
      - rocketmq-net
    environment:
      - NAMESRV_ADDR=rmq-namesrv1:9876;rmq-namesrv2:9876
      - JAVA_OPT_EXT=-Xms512m -Xmx512m -Xmn256m -XX:MaxDirectMemorySize=2g -Drocketmq.namesrv.addr=rmq-namesrv1:9876;rmq-namesrv2:9876
      - TZ=Asia/Shanghai
    volumes:
      - ./data/broker-master/logs:/home/rocketmq/logs
      - ./data/broker-master/store:/home/rocketmq/store
      - ./conf/broker-master.conf:/home/rocketmq/conf/broker.conf
      - ./logs/rocketmq:/var/log/rocketmq
    command: sh -c "mkdir -p /home/rocketmq/logs/rocketmqlogs && sh mqbroker -c /home/rocketmq/conf/broker.conf"
    depends_on:
      - rmq-namesrv1
      - rmq-namesrv2
    restart: always

  rmq-broker-slave:
    image: apache/rocketmq:4.9.7
    container_name: rmq-broker-slave
    ports:
      - "10912:10912"
      - "11911:10911"
      - "11909:10909"
      - "11910:10910"
    networks:
      - rocketmq-net
    environment:
      - NAMESRV_ADDR=rmq-namesrv1:9876;rmq-namesrv2:9876
      - JAVA_OPT_EXT=-Xms512m -Xmx512m -Xmn256m -XX:MaxDirectMemorySize=2g -Drocketmq.namesrv.addr=rmq-namesrv1:9876;rmq-namesrv2:9876
      - TZ=Asia/Shanghai
    volumes:
      - ./data/broker-slave/logs:/home/rocketmq/logs
      - ./data/broker-slave/store:/home/rocketmq/store
      - ./conf/broker-slave.conf:/home/rocketmq/conf/broker.conf
      - ./logs/rocketmq:/var/log/rocketmq
    command: sh -c "mkdir -p /home/rocketmq/logs/rocketmqlogs && sh mqbroker -c /home/rocketmq/conf/broker.conf"
    depends_on:
      - rmq-namesrv1
      - rmq-namesrv2
    restart: always

  rmq-dashboard:
    image: styletang/rocketmq-console-ng:latest
    container_name: rmq-dashboard
    ports:
      - "8082:8080"
    networks:
      - rocketmq-net
    environment:
      - JAVA_OPTS=-Drocketmq.namesrv.addr=rmq-namesrv1:9876;rmq-namesrv2:9876 -Dcom.rocketmq.sendMessageWithVIPChannel=false
      - TZ=Asia/Shanghai
    depends_on:
      - rmq-namesrv1
      - rmq-namesrv2
    restart: always

  rmq-exporter:
    image: apache/rocketmq-exporter:latest
    container_name: rmq-exporter
    ports:
      - "5557:5557"
    networks:
      - rocketmq-net
    environment:
      - JAVA_OPTS=-Xms256m -Xmx256m
      - namesrvAddr=rmq-namesrv1:9876;rmq-namesrv2:9876
      - rocketmq.config.namesrvAddr=rmq-namesrv1:9876;rmq-namesrv2:9876
      - TZ=Asia/Shanghai
    depends_on:
      - rmq-namesrv1
      - rmq-namesrv2
    restart: always

  rmq-prometheus:
    image: prom/prometheus:latest
    container_name: rmq-prometheus
    ports:
      - "9090:9090"
    networks:
      - rocketmq-net
    volumes:
      - ./conf/prometheus.yml:/etc/prometheus/prometheus.yml
      - ./data/prometheus:/prometheus
    user: "0:0"
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.enable-lifecycle'
    restart: always

  rmq-grafana:
    image: grafana/grafana:latest
    container_name: rmq-grafana
    ports:
      - "3000:3000"
    networks:
      - rocketmq-net
    environment:
      - GF_SECURITY_ADMIN_USER=admin
      - GF_SECURITY_ADMIN_PASSWORD=admin
      - TZ=Asia/Shanghai
    volumes:
      - ./data/grafana:/var/lib/grafana
    depends_on:
      - rmq-prometheus
      - rmq-loki
    restart: always

  rmq-loki:
    image: grafana/loki:latest
    container_name: rmq-loki
    ports:
      - "3100:3100"
    networks:
      - rocketmq-net
    volumes:
      - ./conf/loki-config.yml:/etc/loki/local-config.yaml
      - ./data/loki:/loki
    command: -config.file=/etc/loki/local-config.yaml
    restart: always

  rmq-alloy:
    image: grafana/alloy:latest
    container_name: rmq-alloy
    ports:
      - "12345:12345"
    networks:
      - rocketmq-net
    volumes:
      - ./conf/config.alloy:/etc/alloy/config.alloy:ro
      - ${APP_LOG_DIR}:/var/log/myapp:ro
      - ./logs/rocketmq:/var/log/rocketmq:ro
    command:
      - run
      - /etc/alloy/config.alloy
      - --server.http.listen-addr=0.0.0.0:12345
      - --storage.path=/var/lib/alloy/data
    depends_on:
      - rmq-loki
    restart: always
EOF

# ============================================
# 9. 权限验证
# ============================================
echo "=========================================="
echo "权限验证:"
echo "=========================================="
ls -la data/

echo ""
echo "=========================================="
echo "各目录详细信息:"
echo "=========================================="
echo "RocketMQ Broker 目录:"
ls -la data/broker-master/ data/broker-slave/ | grep -E "^d|^total"
echo ""
echo "Prometheus 目录:"
ls -la data/prometheus/
echo ""
echo "Grafana 目录:"
ls -la data/grafana/
echo ""
echo "Loki 目录:"
ls -la data/loki/
echo ""
echo "应用日志目录 (${APP_LOG_DIR}):"
ls -la ${APP_LOG_DIR}/

echo ""
echo "=========================================="
echo "目录结构:"
echo "=========================================="
tree ${PROJECT_DIR} 2>/dev/null || find ${PROJECT_DIR} -type d | sort

# ============================================
# 10. 自动探测 compose 命令
# ============================================
if command -v docker-compose >/dev/null 2>&1; then
    COMPOSE="docker-compose"
elif docker compose version >/dev/null 2>&1; then
    COMPOSE="docker compose"
else
    echo "错误: 未找到 docker-compose 或 docker compose，请先安装。"
    exit 1
fi

echo ""
echo "使用命令: ${COMPOSE}"

# ============================================
# 10.1 写入 .env
# ============================================
echo "APP_LOG_DIR=${APP_LOG_DIR}" > ${PROJECT_DIR}/.env
echo "已写入 .env: APP_LOG_DIR=${APP_LOG_DIR}"

echo ""
echo "校验 docker-compose.yml 语法..."
export APP_LOG_DIR
${COMPOSE} config >/dev/null
if [ $? -ne 0 ]; then
    echo "错误: docker-compose.yml 语法有问题，请检查。"
    exit 1
fi
echo "语法检查通过。"

# ============================================
# 11. 启动所有服务
# ============================================
echo ""
echo "=========================================="
echo "步骤 11: 启动/更新服务"
echo "=========================================="

# 已运行的容器不需要 down/up，compose up -d 会自动跳过未变更的服务
${COMPOSE} up -d --remove-orphans

echo "等待服务启动（30s）..."
sleep 30

${COMPOSE} ps

# ============================================
# 12. 健康检查 + 失败重试
# ============================================
echo ""
echo "=========================================="
echo "步骤 12: 容器健康检查与失败重试"
echo "=========================================="

check_and_restart() {
    local cname="$1"
    local state
    state=$(get_container_state "${cname}")
    if [ "${state}" = "running" ]; then
        echo "✅ [${cname}] running"
        return 0
    else
        echo "⚠️  [${cname}] 状态异常: ${state}"
        return 1
    fi
}

# 第一轮检查
FAILED_CONTAINERS=()
for cname in "${CONTAINERS[@]}"; do
    if ! check_and_restart "${cname}"; then
        FAILED_CONTAINERS+=("${cname}")
    fi
done

# 对异常容器进行重试
if [ ${#FAILED_CONTAINERS[@]} -gt 0 ]; then
    echo ""
    echo "---- 尝试重启异常容器: ${FAILED_CONTAINERS[*]} ----"
    for cname in "${FAILED_CONTAINERS[@]}"; do
        state=$(get_container_state "${cname}")
        if [ "${state}" = "not_found" ]; then
            echo ">>> [${cname}] 容器不存在，重建..."
            ${COMPOSE} up -d --no-deps "${cname}" || true
        else
            echo ">>> [${cname}] 尝试 docker restart..."
            docker restart "${cname}" || true
        fi
    done

    echo "等待 20s 后二次检查..."
    sleep 20

    STILL_FAILED=()
    for cname in "${FAILED_CONTAINERS[@]}"; do
        if ! check_and_restart "${cname}"; then
            STILL_FAILED+=("${cname}")
        fi
    done

    if [ ${#STILL_FAILED[@]} -gt 0 ]; then
        echo ""
        echo "⚠️  以下容器重启后仍未恢复: ${STILL_FAILED[*]}"
        echo "---- 尝试强制重建这些容器 ----"
        for cname in "${STILL_FAILED[@]}"; do
            echo ">>> 强制重建 [${cname}] ..."
            docker rm -f "${cname}" >/dev/null 2>&1 || true
            ${COMPOSE} up -d --no-deps --force-recreate "${cname}" || true
        done
        echo "等待 20s 后最终检查..."
        sleep 20

        FINAL_FAILED=()
        for cname in "${STILL_FAILED[@]}"; do
            if ! check_and_restart "${cname}"; then
                FINAL_FAILED+=("${cname}")
            fi
        done

        if [ ${#FINAL_FAILED[@]} -gt 0 ]; then
            echo ""
            echo "❌ 以下容器最终仍未启动成功: ${FINAL_FAILED[*]}"
            echo "请手动查看日志："
            for cname in "${FINAL_FAILED[@]}"; do
                echo "  docker logs ${cname} --tail 100"
            done
        else
            echo "✅ 所有异常容器已恢复。"
        fi
    else
        echo "✅ 所有异常容器已通过 restart 恢复。"
    fi
else
    echo "✅ 所有容器首次检查均正常。"
fi

# ============================================
# 13. 集群状态
# ============================================
echo ""
echo "查看集群状态"
docker exec rmq-namesrv1 sh -c "sh mqadmin clusterList -n localhost:9876" || true

# ============================================
# 14. 验证 Loki
# ============================================
echo ""
echo "验证 Loki 状态..."
sleep 5
if curl -s http://${HOST_IP}:3100/ready | grep -q "ready"; then
    echo "✅ Loki 已就绪"
else
    echo "⚠️  Loki 未就绪，请查看日志: docker logs rmq-loki --tail 50"
fi

# ============================================
# 15. 验证 Alloy
# ============================================
echo ""
echo "验证 Alloy 是否能读取应用日志目录..."
if docker exec rmq-alloy ls /var/log/myapp/ >/dev/null 2>&1; then
    echo "✅ Alloy 可读取 /var/log/myapp"
    docker exec rmq-alloy ls -lh /var/log/myapp/ || true
else
    echo "⚠️  Alloy 暂时读不到 /var/log/myapp（可能应用还没开始写日志）"
fi

echo ""
echo "=========================================="
echo "✅ 部署完成！"
echo "=========================================="
echo ""
echo "📊 访问地址："
echo "  RocketMQ 控制台: http://${HOST_IP}:8082"
echo "  Prometheus:      http://${HOST_IP}:9090"
echo "  Grafana:         http://${HOST_IP}:3000 (admin/admin)"
echo "  Alloy UI:        http://${HOST_IP}:12345"
echo "  Loki:            http://${HOST_IP}:3100"
echo ""
echo "📌 Grafana 添加 Loki 数据源时，URL 填："
echo "  http://rmq-loki:3100"
echo ""
echo "📝 常用命令："
echo "  查看集群状态: docker exec rmq-namesrv1 sh -c 'sh mqadmin clusterList -n localhost:9876'"
echo "  查看 Topic:   docker exec rmq-namesrv1 sh -c 'sh mqadmin topicList -n localhost:9876'"
echo "  发送测试消息: docker exec rmq-broker-master sh -c 'sh mqadmin sendMessage -n rmq-namesrv1:9876 -t TestTopic -p hello'"
echo "  查看 Alloy:   docker logs rmq-alloy --tail 50"
echo "  查看 Loki:    docker logs rmq-loki --tail 50"
echo "  查看应用日志: ls -lh ${APP_LOG_DIR}/"
echo ""
echo "💡 如需强制全量重建，请执行："
echo "  FORCE_RECREATE=1 bash $0"
echo ""
```





# Linux 基础知识

### 核心概念：Linux/Unix 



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



### shell 脚本 语法

`$1` 表示**脚本或函数的第 1 个位置参数**

- 在脚本里：`bash deploy.sh foo bar` 中的 `foo`
- 在函数里：`myfunc foo bar` 中的 `foo`

|  写法  | 含义                                | 比如                                |
| :----: | :---------------------------------- | :---------------------------------- |
| **$0** | 脚本名（或 shell 名）               | 脚本名（或 shell 名）               |
|   $1   | 第 1 个参数                         | `bash deploy.sh foo bar` 中的 `foo` |
| **….** | 标准错误                            |                                     |
| ${10}  | 第 10 个参数（超过 9 必须加大括号） |                                     |
|   $?   | 上一条命令的退出码                  |                                     |
|   $@   | # 所有参数（分开）                  |                                     |



`数组` : 

````sh
ARR=("a" "b" "c")
echo "${ARR[0]}"          # a
echo "${ARR[@]}"          # 所有元素
echo "${#ARR[@]}"         # 元素个数
ARR+=("d")                # 追加

for x in "${ARR[@]}"; do
    echo "$x"
done
````





























































































































































































































































































