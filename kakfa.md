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
# 一键部署脚本（日志路径对齐版）
# ============================================

set -e

PROJECT_DIR="/root/rocketmq-docker"
HOST_IP="192.168.100.110"
APP_PORT="4567"
APP_LOG_DIR="/root/deploy/rocketmq/logs"   # 与应用部署脚本一致

mkdir -p ${PROJECT_DIR}
cd ${PROJECT_DIR}

# ============================================
# 1. 创建目录
# ============================================
mkdir -p conf
mkdir -p data/broker-master/{logs,store}
mkdir -p data/broker-slave/{logs,store}
mkdir -p data/prometheus
mkdir -p data/grafana
mkdir -p data/loki
mkdir -p logs/rocketmq
mkdir -p ${APP_LOG_DIR}     # 应用日志目录（和 Alloy 挂载对齐）

# ============================================
# 2. 设置目录权限
# ============================================
# RocketMQ: UID:GID = 3000:3000
chown -R 3000:3000 data/broker-master data/broker-slave 2>/dev/null || true

# Prometheus: UID:GID = 65534:65534 (nobody)
chown -R 65534:65534 data/prometheus 2>/dev/null || true

# Grafana: UID:GID = 472:472
chown -R 472:472 data/grafana 2>/dev/null || true

# Loki: UID:GID = 10001:10001
chown -R 10001:10001 data/loki 2>/dev/null || true

# Alloy 读取日志目录（只读挂载，放宽权限即可）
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
      - targets: ['rmq-exporter:5557']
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
tee ${PROJECT_DIR}/docker-compose.yml << 'EOF'
version: '3.8'

networks:
  rocketmq-net:
    driver: bridge

services:

  # ====== NameServer 1 ======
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

  # ====== NameServer 2 ======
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

  # ====== Broker Master ======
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

  # ====== Broker Slave ======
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

  # ====== RocketMQ 控制台 ======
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

  # ====== RocketMQ Exporter ======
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

  # ====== Prometheus ======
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

  # ====== Grafana ======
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

  # ====== Loki ======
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

  # ====== Alloy ======
  rmq-alloy:
    image: grafana/alloy:latest
    container_name: rmq-alloy
    ports:
      - "12345:12345"
    networks:
      - rocketmq-net
    volumes:
      - ./conf/config.alloy:/etc/alloy/config.alloy:ro
      - /root/rocketmq-docker/logs/myapp:/var/log/myapp:ro        # 和应用脚本一致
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

echo ""
echo "校验 docker-compose.yml 语法..."
${COMPOSE} config >/dev/null
if [ $? -ne 0 ]; then
    echo "错误: docker-compose.yml 语法有问题，请检查。"
    exit 1
fi
echo "语法检查通过。"

# ============================================
# 11. 启动所有服务
# ============================================
${COMPOSE} up -d

echo "等待服务启动..."
sleep 30

${COMPOSE} ps

echo ""
echo "查看集群状态"
docker exec rmq-namesrv1 sh -c "sh mqadmin clusterList -n localhost:9876" || true

# ============================================
# 12. 验证 Loki 是否就绪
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
# 13. 验证 Alloy 是否能看到应用日志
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
```





### fasdf



























































































































































































































































































