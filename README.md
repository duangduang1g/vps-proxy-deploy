# vps-proxy-deploy

面向个人 VPS 的 Xray 部署模板，提供 VLESS REALITY 与 Shadowsocks 配置生成、Docker Compose 运行方式、Mihomo 客户端配置和基础运维脚本。

仓库不保存任何可用节点、密钥或连接链接。每台 VPS 均在本地生成独立凭据。

## 使用前提

- 一台 Linux VPS，具备公网 IPv4。
- VPS 已安装 Docker Engine 和 Docker Compose 插件。
- 可用的 Python 3。
- 计划使用的 VLESS 与 Shadowsocks 端口已在云防火墙和系统防火墙中放行，且不与 SSH 或现有服务冲突。

请自行确认使用方式符合所在地法律、网络服务商和云厂商规则。

## 快速部署

在目标 VPS 上执行：

    git clone https://github.com/duangduang1g/vps-proxy-deploy.git
    cd vps-proxy-deploy
    cp .env.example .env
    editor .env
    ./scripts/init.sh

编辑 .env 时至少将 SERVER_IP 改为当前 VPS 公网 IPv4，并按需修改端口和节点名称。init.sh 会通过官方 Xray 容器生成 REALITY 密钥、随机 UUID 和 Shadowsocks 密码，然后生成下列未纳入 Git 的文件：

- .env：包含本机密钥和密码。
- config/config.json：Xray 服务端配置。
- output/mihomo.yaml：Mihomo 或 Clash 客户端配置。
- output/ss-link.txt 与 output/vless-link.txt：连接链接。

部署完成后检查：

    docker compose ps
    ./scripts/check-health.sh
    docker compose logs --tail=80 xray

将 output/mihomo.yaml 导入 Mihomo 客户端，或导入单独的连接链接。不要把 output 目录或 .env 上传到公开位置。

## 更新或迁移

更改 SERVER_IP、端口或伪装目标后，重新渲染并重建容器：

    ./scripts/render-config.sh
    docker compose up -d --force-recreate

迁移到新 VPS 时，建议在新机器重新生成全部密钥和密码。若需要保留原节点身份，可在安全的离线环境中备份并恢复 .env。

## 仓库结构

    docker-compose.yml          Docker 服务定义
    .env.example                不含敏感信息的环境变量示例
    scripts/                    初始化、渲染、健康检查和主机检查脚本
    references/                 Docker、systemd、Mihomo 与运维参考
    SKILL.md                    Codex Skill 使用说明

## 安全说明

- .env、config、output 和 logs 已在 .gitignore 中排除。
- 脚本不会读取或写入任何云账号凭据。
- 默认使用高位端口，部署前应检查监听冲突和可达性。
- docker-compose.yml 默认使用 host 网络。若同机运行其他服务，请先确认端口规划。
- 默认镜像标签为 latest。生产环境宜在验证后改为经过测试的具体版本标签。

## 许可证

[MIT License](LICENSE)。
