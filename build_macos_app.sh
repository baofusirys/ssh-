#!/bin/bash
# 打包为真正的 macOS 原生 .app，并生成可分发的 .dmg（无需 Xcode）
# 用法：bash build_macos_app.sh
set -euo pipefail

APP_NAME="SSH部署工具"
PYTHON_BIN=${PYTHON_BIN:-python3}
BUILD_VENV=".build-venv"
ARCH=$(uname -m)
ARCH_FLAG="-arm64"; [ "$ARCH" = "x86_64" ] && ARCH_FLAG="-x86_64"

say_ok() { printf "\033[32m✔ %s\033[0m\n" "$*"; }
say_do() { printf "\033[33m⧗ %s\033[0m\n" "$*"; }
say_err(){ printf "\033[31m✖ %s\033[0m\n" "$*"; }

say_do "检查 Python…"
command -v "$PYTHON_BIN" >/dev/null || { say_err "未找到 Python 3，请先安装"; exit 1; }
"$PYTHON_BIN" -V

say_do "清理旧产物…"
rm -rf build dist "$BUILD_VENV" "${APP_NAME}.dmg"

say_do "创建专用构建虚拟环境（${ARCH}）…"
arch $ARCH_FLAG "$PYTHON_BIN" -m venv "$BUILD_VENV"
source "$BUILD_VENV/bin/activate"

say_do "升级构建工具并安装依赖（确保为 ${ARCH} 架构的 wheel）…"
arch $ARCH_FLAG pip install -U pip wheel setuptools >/dev/null
arch $ARCH_FLAG pip install -r requirements.txt >/dev/null
arch $ARCH_FLAG pip install "pyinstaller>=6.6.0" >/dev/null
# 准备图标：优先使用 icon.icns；支持从 icon.png 或 icon.ico 自动生成
prepare_icon() {
  if [ -f icon.icns ]; then
    say_ok "检测到 icon.icns，将直接使用"
    return
  fi

  # 若只有 icon.ico，尝试转换为 PNG
  if [ -f icon.ico ] && [ ! -f icon.png ]; then
    say_do "从 icon.ico 生成 icon.png…"
    if sips -s format png icon.ico --out icon.png >/dev/null 2>&1; then
      say_ok "已生成 icon.png"
    else
      say_do "sips 不支持 .ico，使用 Pillow 转换…"
      arch $ARCH_FLAG pip install -q pillow >/dev/null || true
      python3 - <<'PY' || exit 1
from PIL import Image
im = Image.open('icon.ico')
# 选最大帧
if hasattr(im, 'n_frames'):
    biggest = None
    for i in range(getattr(im, 'n_frames', 1)):
        im.seek(i)
        if biggest is None or im.size[0]*im.size[1] > biggest.size[0]*biggest.size[1]:
            biggest = im.copy()
    im = biggest
im = im.convert('RGBA')
# 生成 1024x1024（保持居中）
if im.width != 1024 or im.height != 1024:
    ratio = min(1024/im.width, 1024/im.height)
    nw, nh = int(im.width*ratio), int(im.height*ratio)
    im = im.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
    canvas.paste(im, ((1024-nw)//2, (1024-nh)//2))
    im = canvas
im.save('icon.png', 'PNG')
PY
      [ -f icon.png ] || { say_err "icon.ico 转换失败，请提供 icon.png 或 icon.icns"; exit 1; }
      say_ok "已生成 icon.png"
    fi
  fi

  if [ -f icon.png ]; then
    say_do "从 icon.png 生成 icon.icns…"
    rm -rf icon.iconset
    mkdir -p icon.iconset
    sips -z 16 16     icon.png --out icon.iconset/icon_16x16.png >/dev/null
    sips -z 32 32     icon.png --out icon.iconset/icon_16x16@2x.png >/dev/null
    sips -z 32 32     icon.png --out icon.iconset/icon_32x32.png >/dev/null
    sips -z 64 64     icon.png --out icon.iconset/icon_32x32@2x.png >/dev/null
    sips -z 128 128   icon.png --out icon.iconset/icon_128x128.png >/dev/null
    sips -z 256 256   icon.png --out icon.iconset/icon_128x128@2x.png >/dev/null
    sips -z 256 256   icon.png --out icon.iconset/icon_256x256.png >/dev/null 2>&1 || true
    sips -z 512 512   icon.png --out icon.iconset/icon_256x256@2x.png >/dev/null
    sips -z 512 512   icon.png --out icon.iconset/icon_512x512.png >/dev/null
    # 1024x1024（某些系统需手动提供）
    if ! [ -f icon.iconset/icon_512x512@2x.png ]; then
      sips -z 1024 1024 icon.png --out icon.iconset/icon_512x512@2x.png >/dev/null 2>&1 || cp icon.iconset/icon_512x512.png icon.iconset/icon_512x512@2x.png
    fi
    iconutil -c icns icon.iconset -o icon.icns >/dev/null
    rm -rf icon.iconset
    [ -f icon.icns ] && say_ok "已生成 icon.icns" || { say_err "icon.icns 生成失败"; exit 1; }
  fi
}

say_do "处理应用图标（icon.ico/icon.png/icon.icns）…"
prepare_icon


say_do "打包 .app（PyInstaller onedir + windowed）…"
# 组装 PyInstaller 参数，避免空参数导致解析异常
PYI_ARGS=(
  --noconfirm --clean
  --windowed --onedir
  --name "$APP_NAME"
  main.py
)
if [ -f icon.icns ]; then
  PYI_ARGS+=(--icon icon.icns)
fi
arch $ARCH_FLAG pyinstaller "${PYI_ARGS[@]}"
say_ok "已生成 dist/${APP_NAME}.app"

say_do "（可选）进行 ad-hoc 签名，减少兼容性告警…"
codesign -s - --deep -f "dist/${APP_NAME}.app" 2>/dev/null || true

say_do "创建 DMG…"
TMP_DIR="dmg_src"
rm -rf "$TMP_DIR"; mkdir -p "$TMP_DIR"
cp -R "dist/${APP_NAME}.app" "$TMP_DIR/"
hdiutil create -volname "$APP_NAME" -srcfolder "$TMP_DIR" -ov -format UDZO "${APP_NAME}.dmg" >/dev/null
rm -rf "$TMP_DIR"
say_ok "已生成 ${APP_NAME}.dmg"

cat <<EOF

================ 构建完成 ================
• 应用：dist/${APP_NAME}.app  （双击直接运行，无需终端）
• 安装盘：${APP_NAME}.dmg   （可分发，用户拖到“应用程序”即可）

首次打开仍弹出安全提示？
- 没有开发者证书：让用户“右键 → 打开 → 仍要打开”（只需一次）
- 有开发者证书：请将证书名称替换后执行：
  codesign -s "Developer ID Application: 你的名称 (TEAMID)" --deep --force --options runtime dist/${APP_NAME}.app
  xcrun notarytool submit ${APP_NAME}.dmg --apple-id <你的AppleID> --team-id <TEAMID> --password <App专用密码> --wait

提示：本脚本不会安装系统级依赖；仅在本地虚拟环境中安装构建所需依赖。
=========================================
EOF

