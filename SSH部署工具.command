#!/bin/bash

# SSH 部署工具 - Mac 版本
# 双击运行此文件即可启动应用

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   SSH 部署工具 - Mac 版本${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 检查 Python 是否安装
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ 错误: 未找到 Python 3${NC}"
    echo "请先安装 Python 3.8 或更高版本"
    echo "访问: https://www.python.org/downloads/"
    sleep 5
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}✅ 已找到 Python: $PYTHON_VERSION${NC}"
echo ""

# 使用用户主目录的虚拟环境（只创建一次）
VENV_DIR="$HOME/.sshupload_venv"

if [ ! -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}📦 首次运行，创建虚拟环境...${NC}"
    python3 -m venv "$VENV_DIR"
    echo -e "${GREEN}✅ 虚拟环境创建完成${NC}"
    echo ""

    # 升级 pip
    echo -e "${YELLOW}📦 升级 pip...${NC}"
    source "$VENV_DIR/bin/activate"
    pip install --upgrade pip -q 2>/dev/null || pip install --upgrade pip
    echo -e "${GREEN}✅ pip 已升级${NC}"
    echo ""

    # 安装依赖
    echo -e "${YELLOW}📦 安装依赖（这可能需要 1-2 分钟）...${NC}"
    pip install paramiko PyQt6 -q 2>/dev/null || pip install paramiko PyQt6
    echo -e "${GREEN}✅ 依赖安装完成${NC}"
    echo ""
else
    echo -e "${GREEN}✅ 虚拟环境已存在${NC}"
    echo ""
    source "$VENV_DIR/bin/activate"
fi

# 切换到脚本目录
cd "$SCRIPT_DIR"

# 检查 main.py 是否存在
if [ ! -f "main.py" ]; then
    echo -e "${RED}❌ 错误: 未找到 main.py${NC}"
    sleep 5
    exit 1
fi

# 启动应用
echo -e "${GREEN}🚀 启动应用...${NC}"
echo ""

# 在后台启动应用，不阻塞脚本
python3 main.py > /dev/null 2>&1 &
APP_PID=$!

sleep 2
echo -e "${GREEN}✅ 应用已启动${NC}"
echo ""
echo "提示: 关闭此窗口不会影响应用运行"
echo "按 Ctrl+C 可以停止应用"
echo ""

# 等待应用进程
wait $APP_PID 2>/dev/null || true

