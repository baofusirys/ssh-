#!/bin/bash

# SSH 部署工具 - 简单 DMG 打包（推荐）
# 这个方式直接使用 .command 文件，无需复杂的应用包签名

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}   SSH 部署工具 - DMG 打包（简单版）${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 清理旧文件
echo -e "${YELLOW}🧹 清理旧文件...${NC}"
rm -rf dmg_temp "SSH部署工具.dmg"
echo -e "${GREEN}✅ 清理完成${NC}"
echo ""

# 创建临时目录
echo -e "${YELLOW}📁 创建临时目录...${NC}"
mkdir -p dmg_temp
echo -e "${GREEN}✅ 临时目录已创建${NC}"
echo ""

# 复制文件到临时目录
echo -e "${YELLOW}📦 复制文件...${NC}"
cp "SSH部署工具.command" dmg_temp/
cp main.py dmg_temp/
cp requirements.txt dmg_temp/
echo -e "${GREEN}✅ 文件已复制${NC}"
echo ""

# 创建 DMG
echo -e "${YELLOW}💿 创建 DMG 文件...${NC}"
hdiutil create -volname "SSH部署工具" \
    -srcfolder dmg_temp \
    -ov -format UDZO \
    "SSH部署工具.dmg"

echo -e "${GREEN}✅ DMG 文件创建完成${NC}"
echo ""

# 清理临时文件
echo -e "${YELLOW}🧹 清理临时文件...${NC}"
rm -rf dmg_temp
echo -e "${GREEN}✅ 清理完成${NC}"
echo ""

# 显示结果
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   打包完成！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "📦 生成的文件："
echo "  • SSH部署工具.dmg       - 可分发的 DMG 文件"
echo ""
echo "🚀 使用方法："
echo "  1. 双击 SSH部署工具.dmg"
echo "  2. 双击 SSH部署工具.command 即可运行"
echo ""
echo "✨ 特点："
echo "  ✓ 简单快速"
echo "  ✓ 无需签名"
echo "  ✓ 用户可直接运行"
echo ""
echo "📝 说明："
echo "  • 第一次运行会自动创建虚拟环境和安装依赖"
echo "  • 后续运行会很快"
echo "  • 虚拟环境保存在 ~/.sshupload_venv"
echo ""

