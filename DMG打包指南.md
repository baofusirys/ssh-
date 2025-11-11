# Mac DMG 打包指南（不使用 Xcode）

## 📋 目录
1. [方式一：使用原生命令行工具（推荐）](#方式一使用原生命令行工具推荐)
2. [方式二：使用 create-dmg 工具](#方式二使用-create-dmg-工具)
3. [方式三：使用 appdmg](#方式三使用-appdmg)
4. [方式四：使用 PyInstaller + DMG](#方式四使用-pyinstaller--dmg)

---

## 方式一：使用原生命令行工具（推荐）

**优点**：无需安装额外工具，完全免费，Mac 原生支持

### 步骤 1：创建应用包结构

```bash
# 创建应用包目录
mkdir -p "SSH部署工具.app/Contents/MacOS"
mkdir -p "SSH部署工具.app/Contents/Resources"

# 复制启动脚本
cp SSH部署工具.command "SSH部署工具.app/Contents/MacOS/SSH部署工具"

# 复制 Python 文件
cp main.py "SSH部署工具.app/Contents/MacOS/"
cp requirements.txt "SSH部署工具.app/Contents/MacOS/"
```

### 步骤 2：创建 Info.plist 文件

在 `SSH部署工具.app/Contents/` 下创建 `Info.plist`：

```xml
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
```

### 步骤 3：创建 DMG 文件

```bash
# 创建临时目录
mkdir -p dmg_temp
cp -r "SSH部署工具.app" dmg_temp/

# 创建 DMG（方法 A：简单方式）
hdiutil create -volname "SSH部署工具" \
  -srcfolder dmg_temp \
  -ov -format UDZO \
  "SSH部署工具.dmg"

# 清理临时文件
rm -rf dmg_temp
```

---

## 方式二：使用 create-dmg 工具

**优点**：功能强大，支持自定义背景、图标位置等

### 安装

```bash
brew install create-dmg
```

### 使用

```bash
create-dmg \
  --volname "SSH部署工具" \
  --volicon "icon.icns" \
  --window-pos 200 120 \
  --window-size 800 400 \
  --icon-size 100 \
  --icon "SSH部署工具.app" 200 190 \
  --hide-extension "SSH部署工具.app" \
  --app-drop-link 600 185 \
  "SSH部署工具.dmg" \
  "dmg_temp/"
```

---

## 方式三：使用 appdmg

**优点**：配置文件方式，易于自动化

### 安装

```bash
npm install -g appdmg
```

### 创建配置文件 (appdmg.json)

```json
{
  "title": "SSH部署工具",
  "icon": "icon.icns",
  "background": "background.png",
  "icon-size": 100,
  "contents": [
    {
      "x": 200,
      "y": 190,
      "type": "file",
      "path": "SSH部署工具.app"
    },
    {
      "x": 600,
      "y": 190,
      "type": "link",
      "path": "/Applications"
    }
  ]
}
```

### 使用

```bash
appdmg appdmg.json SSH部署工具.dmg
```

---

## 方式四：使用 PyInstaller + DMG

**优点**：将 Python 应用打包成独立的 .app，然后转换为 DMG

### 步骤 1：安装 PyInstaller

```bash
pip install pyinstaller
```

### 步骤 2：创建 spec 文件

```bash
pyinstaller --onefile --windowed \
  --name "SSH部署工具" \
  --icon icon.icns \
  main.py
```

### 步骤 3：创建 DMG

```bash
# 创建临时目录
mkdir -p dmg_temp
cp -r dist/SSH部署工具.app dmg_temp/

# 创建 DMG
hdiutil create -volname "SSH部署工具" \
  -srcfolder dmg_temp \
  -ov -format UDZO \
  "SSH部署工具.dmg"

# 清理
rm -rf dmg_temp
```

---

## 🎯 推荐方案

### 对于你的项目，推荐使用：**方式一 + 方式二**

1. **快速打包**：使用方式一的原生命令行
2. **美化界面**：使用方式二的 create-dmg 添加背景和图标

### 完整脚本示例

见下一个文件：`build_dmg.sh`

---

## 📝 常见问题

### Q: 如何添加应用图标？
A: 需要 `.icns` 格式的图标文件，可以用 `iconutil` 转换

### Q: DMG 文件太大怎么办？
A: 使用 `UDZO` 格式（已压缩），或者排除不必要的文件

### Q: 如何签名和公证？
A: 需要 Apple 开发者账号，使用 `codesign` 和 `xcrun notarytool`

### Q: 用户打开时提示"无法打开"？
A: 需要签名，或者用户需要在安全性设置中允许

---

## 🔗 参考资源

- [Apple 官方 DMG 文档](https://developer.apple.com/library/archive/documentation/CoreFoundation/Conceptual/CFBundles/BundleTypes/BundleTypes.html)
- [create-dmg GitHub](https://github.com/sindresorhus/create-dmg)
- [appdmg GitHub](https://github.com/LinusU/appdmg)
- [PyInstaller 文档](https://pyinstaller.org/)

