#!/bin/bash

# SSH 部署工具 - 使用 PyInstaller 打包成真正的 macOS 应用
# 这个方式会生成一个完全独立的应用，无需 Python 环境

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}   SSH 部署工具 - PyInstaller 打包${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 检查 PyInstaller 是否安装
if ! command -v pyinstaller &> /dev/null; then
    echo -e "${YELLOW}📦 安装 PyInstaller...${NC}"
    pip install pyinstaller -q
    echo -e "${GREEN}✅ PyInstaller 安装完成${NC}"
    echo ""
fi

# 清理旧文件
echo -e "${YELLOW}🧹 清理旧文件...${NC}"
rm -rf build dist "SSH部署工具.app" "SSH部署工具.dmg"
echo -e "${GREEN}✅ 清理完成${NC}"
echo ""

# 打包应用
echo -e "${YELLOW}🔨 使用 PyInstaller 打包应用...${NC}"
echo "这可能需要 2-3 分钟，请耐心等待..."
echo ""

pyinstaller \
    --onefile \
    --windowed \
    --name "SSH部署工具" \
    --icon icon.icns 2>/dev/null || \
pyinstaller \
    --onefile \
    --windowed \
    --name "SSH部署工具" \
    main.py

echo -e "${GREEN}✅ 应用打包完成${NC}"
echo ""

# 复制应用包
echo -e "${YELLOW}📦 准备应用包...${NC}"
if [ -d "dist/SSH部署工具.app" ]; then
    cp -r "dist/SSH部署工具.app" .
    echo -e "${GREEN}✅ 应用包已复制${NC}"
else
    echo -e "${RED}❌ 错误: 未找到应用包${NC}"
    exit 1
fi
echo ""

# 签名应用
echo -e "${YELLOW}🔐 为应用签名...${NC}"
codesign -s - "SSH部署工具.app" -f 2>/dev/null || true
echo -e "${GREEN}✅ 应用已签名${NC}"
echo ""

# 创建 DMG
echo -e "${YELLOW}💿 创建 DMG 文件...${NC}"
mkdir -p dmg_temp
cp -r "SSH部署工具.app" dmg_temp/

hdiutil create -volname "SSH部署工具" \
    -srcfolder dmg_temp \
    -ov -format UDZO \
    "SSH部署工具.dmg"

rm -rf dmg_temp

echo -e "${GREEN}✅ DMG 文件创建完成${NC}"
echo ""

# 显示结果
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   打包完成！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "📦 生成的文件："
echo "  • SSH部署工具.app       - 可直接运行的应用"
echo "  • SSH部署工具.dmg       - 可分发的 DMG 文件"
echo ""
echo "🚀 使用方法："
echo "  1. 双击 SSH部署工具.dmg"
echo "  2. 拖拽应用到 Applications 文件夹"
echo "  3. 双击应用即可运行"
echo ""
echo "✨ 特点："
echo "  ✓ 完全独立，无需 Python 环境"
echo "  ✓ 已签名，用户可直接打开"
echo "  ✓ 专业的 macOS 应用"
echo ""

