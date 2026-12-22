---
name: acquiring-disk-image-with-dd-and-dcfldd
description: 使用 `dd` 和 `dcfldd` 创建取证级别的逐位磁盘镜像，并通过哈希校验保持证据完整性。
domain: cybersecurity
subdomain: digital-forensics
tags:
- forensics
- disk-imaging
- evidence-acquisition
- dd
- dcfldd
- hash-verification
version: '1.0'
author: mahipal
license: Apache-2.0
nist_csf:
- RS.AN-01
- RS.AN-03
- DE.AE-02
- RS.MA-01
---

# 使用 `dd` 和 `dcfldd` 获取磁盘镜像

## 适用场景
- 需要为调查创建可疑磁盘的取证副本时
- 在事件响应过程中，需要在分析前保全易失性的磁盘证据时
- 执法或法律程序要求经过验证的逐位副本时
- 对存储设备进行任何破坏性分析之前
- 从物理硬盘、USB 设备或存储卡获取镜像时

## 前提条件
- 基于 Linux 的取证工作站（SIFT、Kali 或任意 Linux 发行版）
- `dd`（所有 Linux 系统默认预装）或 `dcfldd`（增强版取证工具）
- 写阻断器硬件，或已配置软件写阻断
- 目标驱动器有足够存储空间（大于源设备）
- 取证工作站具备 root/sudo 权限
- SHA-256 或 MD5 哈希工具（`sha256sum`、`md5sum`）

## 工作流

### 步骤 1：识别目标设备并启用写保护

```bash
# 列出所有已连接的块设备以识别目标设备
lsblk -o NAME,SIZE,TYPE,MOUNTPOINT,MODEL

# 验证设备详情
fdisk -l /dev/sdb

# 启用软件写阻断（如果没有硬件阻断器）
blockdev --setro /dev/sdb

# 验证只读状态
blockdev --getro /dev/sdb
# Output: 1 (means read-only is enabled)

# 另一种做法是使用 udev 规则实现持久化写阻断
echo 'SUBSYSTEM=="block", ATTRS{serial}=="WD-WCAV5H861234", ATTR{ro}="1"' > /etc/udev/rules.d/99-writeblock.rules
udevadm control --reload-rules
```

### 步骤 2：准备目标介质并记录源设备信息

```bash
# 创建案件目录结构
mkdir -p /cases/case-2024-001/{images,hashes,logs,notes}

# 记录源驱动器信息
hdparm -I /dev/sdb > /cases/case-2024-001/notes/source_drive_info.txt

# 记录序列号和型号
smartctl -i /dev/sdb >> /cases/case-2024-001/notes/source_drive_info.txt

# 在镜像前对源设备进行哈希
sha256sum /dev/sdb | tee /cases/case-2024-001/hashes/source_hash_before.txt
```

### 步骤 3：使用 `dd` 获取镜像

```bash
# 基本的 dd 采集，包含进度显示和错误处理
dd if=/dev/sdb of=/cases/case-2024-001/images/evidence.dd \
   bs=4096 \
   conv=noerror,sync \
   status=progress 2>&1 | tee /cases/case-2024-001/logs/dd_acquisition.log

# 压缩镜像以节省空间
dd if=/dev/sdb bs=4096 conv=noerror,sync status=progress | \
   gzip -c > /cases/case-2024-001/images/evidence.dd.gz

# 使用 dd 仅获取部分内容
dd if=/dev/sdb of=/cases/case-2024-001/images/first_1gb.dd \
   bs=1M count=1024 status=progress
```

### 步骤 4：使用 `dcfldd` 获取镜像（推荐的取证方法）

```bash
# 如果未安装，先安装 dcfldd
apt-get install dcfldd

# 使用内置哈希和分割输出采集镜像
dcfldd if=/dev/sdb \
   of=/cases/case-2024-001/images/evidence.dd \
   hash=sha256,md5 \
   hashwindow=1G \
   hashlog=/cases/case-2024-001/hashes/acquisition_hashes.txt \
   bs=4096 \
   conv=noerror,sync \
   errlog=/cases/case-2024-001/logs/dcfldd_errors.log

# 将大镜像拆分为更易管理的分段
dcfldd if=/dev/sdb \
   of=/cases/case-2024-001/images/evidence.dd \
   hash=sha256 \
   hashlog=/cases/case-2024-001/hashes/split_hashes.txt \
   bs=4096 \
   split=2G \
   splitformat=aa

# 使用验证通道进行采集
dcfldd if=/dev/sdb \
   of=/cases/case-2024-001/images/evidence.dd \
   hash=sha256 \
   hashlog=/cases/case-2024-001/hashes/verification.txt \
   vf=/cases/case-2024-001/images/evidence.dd \
   verifylog=/cases/case-2024-001/logs/verify.log
```

### 步骤 5：验证镜像完整性

```bash
# 对已获取镜像进行哈希
sha256sum /cases/case-2024-001/images/evidence.dd | \
   tee /cases/case-2024-001/hashes/image_hash.txt

# 比较源文件和镜像哈希
diff <(sha256sum /dev/sdb | awk '{print $1}') \
     <(sha256sum /cases/case-2024-001/images/evidence.dd | awk '{print $1}')

# 如果使用分割镜像，则验证每个分段
sha256sum /cases/case-2024-001/images/evidence.dd.* | \
   tee /cases/case-2024-001/hashes/split_image_hashes.txt

# 重新对源设备进行哈希，确认没有发生变化
sha256sum /dev/sdb | tee /cases/case-2024-001/hashes/source_hash_after.txt
diff /cases/case-2024-001/hashes/source_hash_before.txt \
     /cases/case-2024-001/hashes/source_hash_after.txt
```

### 步骤 6：记录采集过程

```bash
# 生成采集报告
cat << 'EOF' > /cases/case-2024-001/notes/acquisition_report.txt
DISK IMAGE ACQUISITION REPORT
==============================
Case Number: 2024-001
Date/Time: $(date -u +"%Y-%m-%d %H:%M:%S UTC")
Examiner: [Name]

Source Device: /dev/sdb
Model: [from hdparm output]
Serial: [from hdparm output]
Size: [from fdisk output]

Acquisition Tool: dcfldd v1.9.1
Block Size: 4096
Write Blocker: [Hardware/Software model]

Image File: evidence.dd
Image Hash (SHA-256): [from hash file]
Source Hash (SHA-256): [from hash file]
Hash Match: YES/NO

Errors During Acquisition: [from error log]
EOF

# 压缩日志以便归档
tar -czf /cases/case-2024-001/acquisition_package.tar.gz \
   /cases/case-2024-001/hashes/ \
   /cases/case-2024-001/logs/ \
   /cases/case-2024-001/notes/
```

## 关键概念

| 概念 | 说明 |
|---------|-------------|
| 逐位副本 | 源介质的精确复制件，包括未分配空间和空闲片段 |
| 写阻断器 | 防止对证据介质写入的硬件或软件机制 |
| 哈希验证 | 用于证明完整性的密码学哈希比对 |
| 块大小（`bs`） | 影响速度的传输块大小；在取证中常用 4096 或 64K |
| `conv=noerror,sync` | 遇到读取错误时继续，并用零填充以保持偏移对齐 |
| 证据链 | 证明证据未被篡改的完整记录链 |
| 分割镜像 | 将大镜像拆分为更小文件，便于存储和运输 |
| 原始/`dd` 格式 | 不含元数据容器开销的逐位镜像格式 |

## 工具与系统

| 工具 | 用途 |
|------|---------|
| `dd` | 用于原始镜像的标准 Unix 磁盘复制工具 |
| `dcfldd` | 美国国防部计算机取证实验室增强版 `dd`，支持哈希 |
| `dc3dd` | 另一款来自美国国防部网络犯罪中心的取证 `dd` 变体 |
| `sha256sum` | 用于完整性验证的 SHA-256 哈希计算 |
| `blockdev` | 将 Linux 块设备设置为只读模式的命令 |
| `hdparm` | 用于驱动器识别和参数报告 |
| `smartctl` | 用于检索驱动器健康和识别所需的 S.M.A.R.T. 数据 |
| `lsblk` | 块设备枚举和识别工具 |

## 常见场景

**场景 1：获取一台可疑笔记本硬盘**
通过 Tableau T35u 硬件写阻断器连接硬盘，将其识别为 `/dev/sdb`，使用带 SHA-256 哈希的 `dcfldd`，拆分为 4GB 分段以便刻录到 DVD 归档，确认哈希一致，并记录到案件笔记中。

**场景 2：从被入侵的工作站镜像 USB 闪存盘**
使用 `blockdev --setro` 进行软件写阻断，使用 `dcfldd` 采集并同时计算 MD5 和 SHA-256，镜像体积足够小，可保存为单文件，完成验证后存放到加密的案件驱动器中。
