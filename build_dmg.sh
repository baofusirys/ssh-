#!/bin/bash

# SSH 部署工具 - DMG 打包脚本
# 使用方法: bash build_dmg.sh [方式]
# 方式: simple(默认) | create-dmg | pyinstaller

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 配置
APP_NAME="SSH部署工具"
BUNDLE_ID="com.sshupload.app"
VERSION="1.0"
BUILD_METHOD="${1:-simple}"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}   SSH 部署工具 - DMG 打包${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# 检查必要文件
check_files() {
    echo -e "${YELLOW}📋 检查必要文件...${NC}"
    
    if [ ! -f "main.py" ]; then
        echo -e "${RED}❌ 错误: 未找到 main.py${NC}"
        exit 1
    fi
    
    if [ ! -f "requirements.txt" ]; then
        echo -e "${RED}❌ 错误: 未找到 requirements.txt${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}✅ 所有必要文件已找到${NC}"
    echo ""
}

# 方式一：简单打包（原生命令行）
build_simple() {
    echo -e "${YELLOW}🔨 使用方式一：原生命令行工具${NC}"
    echo ""
    
    # 清理旧文件
    rm -rf "${APP_NAME}.app" dmg_temp "${APP_NAME}.dmg"
    
    # 创建应用包结构
    echo -e "${YELLOW}📦 创建应用包结构...${NC}"
    mkdir -p "${APP_NAME}.app/Contents/MacOS"
    mkdir -p "${APP_NAME}.app/Contents/Resources"
    
    # 复制启动脚本
    cp "SSH部署工具.command" "${APP_NAME}.app/Contents/MacOS/${APP_NAME}"
    chmod +x "${APP_NAME}.app/Contents/MacOS/${APP_NAME}"
    
    # 复制 Python 文件
    cp main.py "${APP_NAME}.app/Contents/MacOS/"
    cp requirements.txt "${APP_NAME}.app/Contents/MacOS/"
    
    # 创建 Info.plist
    echo -e "${YELLOW}📝 创建 Info.plist...${NC}"
    cat > "${APP_NAME}.app/Contents/Info.plist" << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key>
    <string>zh_CN</string>
    <key>CFBundleExecutable</key>
    <string>SSH部署工具</string>
    <key>CFBundleIdentifier</key>
    <string>com.sshupload.app</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundleName</key>
    <string>SSH部署工具</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0</string>
    <key>CFBundleVersion</key>
    <string>1</string>
</dict>
</plist>
EOF
    
    # 创建临时目录
    echo -e "${YELLOW}📁 创建临时目录...${NC}"
    mkdir -p dmg_temp
    cp -r "${APP_NAME}.app" dmg_temp/
    
    # 创建 DMG
    echo -e "${YELLOW}💿 创建 DMG 文件...${NC}"
    hdiutil create -volname "${APP_NAME}" \
        -srcfolder dmg_temp \
        -ov -format UDZO \
        "${APP_NAME}.dmg"
    
    # 清理
    echo -e "${YELLOW}🧹 清理临时文件...${NC}"
    rm -rf dmg_temp
    
    echo -e "${GREEN}✅ DMG 打包完成！${NC}"
    echo -e "${GREEN}📦 输出文件: ${APP_NAME}.dmg${NC}"
}

# 方式二：使用 create-dmg
build_create_dmg() {
    echo -e "${YELLOW}🔨 使用方式二：create-dmg 工具${NC}"
    echo ""
    
    # 检查 create-dmg 是否安装
    if ! command -v create-dmg &> /dev/null; then
        echo -e "${YELLOW}📦 安装 create-dmg...${NC}"
        brew install create-dmg
    fi
    
    # 清理旧文件
    rm -rf "${APP_NAME}.app" dmg_temp "${APP_NAME}.dmg"
    
    # 创建应用包
    mkdir -p "${APP_NAME}.app/Contents/MacOS"
    mkdir -p "${APP_NAME}.app/Contents/Resources"
    
    cp "SSH部署工具.command" "${APP_NAME}.app/Contents/MacOS/${APP_NAME}"
    chmod +x "${APP_NAME}.app/Contents/MacOS/${APP_NAME}"
    cp main.py "${APP_NAME}.app/Contents/MacOS/"
    cp requirements.txt "${APP_NAME}.app/Contents/MacOS/"
    
    # 创建 Info.plist
    cat > "${APP_NAME}.app/Contents/Info.plist" << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key>
    <string>zh_CN</string>
    <key>CFBundleExecutable</key>
    <string>SSH部署工具</string>
    <key>CFBundleIdentifier</key>
    <string>com.sshupload.app</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundleName</key>
    <string>SSH部署工具</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0</string>
    <key>CFBundleVersion</key>
    <string>1</string>
</dict>
</plist>
EOF
    
    mkdir -p dmg_temp
    cp -r "${APP_NAME}.app" dmg_temp/
    
    echo -e "${YELLOW}💿 创建 DMG 文件...${NC}"
    create-dmg \
        --volname "${APP_NAME}" \
        --window-pos 200 120 \
        --window-size 800 400 \
        --icon-size 100 \
        --icon "${APP_NAME}.app" 200 190 \
        --hide-extension "${APP_NAME}.app" \
        --app-drop-link 600 185 \
        "${APP_NAME}.dmg" \
        dmg_temp/
    
    rm -rf dmg_temp
    
    echo -e "${GREEN}✅ DMG 打包完成！${NC}"
    echo -e "${GREEN}📦 输出文件: ${APP_NAME}.dmg${NC}"
}

# 主程序
main() {
    check_files
    
    case "$BUILD_METHOD" in
        simple)
            build_simple
            ;;
        create-dmg)
            build_create_dmg
            ;;
        *)
            echo -e "${RED}❌ 未知的打包方式: $BUILD_METHOD${NC}"
            echo "支持的方式: simple, create-dmg"
            exit 1
            ;;
    esac
    
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}   打包完成！${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo "📦 DMG 文件已生成: ${APP_NAME}.dmg"
    echo "💾 应用包已生成: ${APP_NAME}.app"
    echo ""
    echo "下一步:"
    echo "1. 双击 ${APP_NAME}.dmg 查看效果"
    echo "2. 可选：签名和公证（需要 Apple 开发者账号）"
    echo ""
}

main

