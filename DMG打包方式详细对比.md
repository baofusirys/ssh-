# DMG 打包方式详细对比

## 📊 功能对比表

| 功能特性 | 方式一 | 方式二 | 方式三 | 方式四 |
|---------|-------|-------|-------|-------|
| **工具名称** | 原生命令行 | create-dmg | appdmg | PyInstaller |
| **安装难度** | ⭐ | ⭐⭐ | ⭐⭐⭐ | ⭐⭐ |
| **打包速度** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐ |
| **文件大小** | 小 | 小 | 小 | 大 |
| **自定义程度** | 低 | 高 | 很高 | 很高 |
| **用户体验** | 一般 | 好 | 很好 | 最好 |
| **依赖环境** | 无 | Homebrew | Node.js | Python |
| **是否需要签名** | 是 | 是 | 是 | 是 |
| **推荐指数** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |

---

## 🔍 详细对比

### 方式一：原生命令行工具

#### 原理
使用 macOS 内置的 `hdiutil` 命令创建 DMG 文件。

#### 优点
- ✅ 无需安装任何工具
- ✅ 完全免费
- ✅ Mac 原生支持
- ✅ 最快速（< 1 分钟）
- ✅ 最简单

#### 缺点
- ❌ 无法自定义背景
- ❌ 无法自定义图标位置
- ❌ 外观不够专业

#### 适用场景
- 快速测试
- 内部分发
- 开发阶段

#### 命令示例
```bash
# 创建应用包
mkdir -p "SSH部署工具.app/Contents/MacOS"
cp main.py "SSH部署工具.app/Contents/MacOS/"

# 创建 DMG
hdiutil create -volname "SSH部署工具" \
  -srcfolder dmg_temp \
  -ov -format UDZO \
  "SSH部署工具.dmg"
```

#### 文件大小
- 应用包：~50-100 MB（取决于依赖）
- DMG 文件：~20-40 MB（已压缩）

---

### 方式二：create-dmg 工具

#### 原理
基于 `hdiutil` 的包装工具，提供更友好的 API。

#### 优点
- ✅ 功能强大
- ✅ 支持自定义背景
- ✅ 支持自定义图标位置
- ✅ 支持应用链接
- ✅ 专业外观
- ✅ 易于使用

#### 缺点
- ❌ 需要安装 Homebrew
- ❌ 需要安装 create-dmg
- ❌ 速度比方式一慢

#### 适用场景
- 正式发布
- 需要专业外观
- 用户分发

#### 安装
```bash
brew install create-dmg
```

#### 命令示例
```bash
create-dmg \
  --volname "SSH部署工具" \
  --window-pos 200 120 \
  --window-size 800 400 \
  --icon-size 100 \
  --icon "SSH部署工具.app" 200 190 \
  --hide-extension "SSH部署工具.app" \
  --app-drop-link 600 185 \
  "SSH部署工具.dmg" \
  dmg_temp/
```

#### 文件大小
- DMG 文件：~20-40 MB（已压缩）

---

### 方式三：appdmg 工具

#### 原理
使用 Node.js 编写的 DMG 创建工具，支持配置文件。

#### 优点
- ✅ 配置文件方式
- ✅ 易于自动化
- ✅ 支持复杂定制
- ✅ 支持自定义背景图片
- ✅ 支持多语言

#### 缺点
- ❌ 需要 Node.js
- ❌ 需要 npm
- ❌ 学习曲线较陡

#### 适用场景
- 需要复杂定制
- CI/CD 自动化
- 大规模分发

#### 安装
```bash
npm install -g appdmg
```

#### 配置文件示例 (appdmg.json)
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

#### 使用
```bash
appdmg appdmg.json SSH部署工具.dmg
```

---

### 方式四：PyInstaller + DMG

#### 原理
先用 PyInstaller 将 Python 应用打包成独立的 .app，再转换为 DMG。

#### 优点
- ✅ 打包成独立应用
- ✅ 无需 Python 环境
- ✅ 用户体验最好
- ✅ 可以添加应用图标
- ✅ 可以签名和公证

#### 缺点
- ❌ 文件较大（100-200 MB）
- ❌ 打包时间较长（3-5 分钟）
- ❌ 需要 PyInstaller

#### 适用场景
- 最终发布版本
- 需要最好的用户体验
- 需要签名和公证

#### 安装
```bash
pip install pyinstaller
```

#### 使用
```bash
# 创建 spec 文件
pyinstaller --onefile --windowed \
  --name "SSH部署工具" \
  --icon icon.icns \
  main.py

# 创建 DMG
hdiutil create -volname "SSH部署工具" \
  -srcfolder dist \
  -ov -format UDZO \
  "SSH部署工具.dmg"
```

#### 文件大小
- 应用包：~100-200 MB
- DMG 文件：~50-100 MB（已压缩）

---

## 🎯 选择建议

### 场景一：快速测试
**推荐：方式一**
```bash
bash build_dmg.sh simple
```
- 最快速
- 无需额外工具
- 适合开发阶段

### 场景二：正式发布
**推荐：方式二**
```bash
bash build_dmg.sh create-dmg
```
- 专业外观
- 易于使用
- 适合用户分发

### 场景三：大规模分发
**推荐：方式四 + 签名 + 公证**
```bash
pyinstaller --onefile --windowed main.py
codesign -s - dist/SSH部署工具.app
xcrun notarytool submit SSH部署工具.dmg
```
- 最独立
- 最安全
- 最专业

### 场景四：CI/CD 自动化
**推荐：方式三**
```bash
npm install -g appdmg
appdmg appdmg.json SSH部署工具.dmg
```
- 配置文件方式
- 易于自动化
- 易于版本控制

---

## 📋 完整工作流

### 快速工作流（推荐）
```bash
# 1. 测试应用
bash SSH部署工具.command

# 2. 打包 DMG（方式一）
bash build_dmg.sh simple

# 3. 测试 DMG
open SSH部署工具.dmg

# 4. 分发
# 上传 SSH部署工具.dmg 到网站或云存储
```

### 专业工作流
```bash
# 1. 测试应用
bash SSH部署工具.command

# 2. 打包 DMG（方式二）
bash build_dmg.sh create-dmg

# 3. 签名应用
codesign -s - SSH部署工具.app

# 4. 测试 DMG
open SSH部署工具.dmg

# 5. 分发
# 上传 SSH部署工具.dmg 到网站或云存储
```

### 企业工作流
```bash
# 1. 使用 PyInstaller 打包
pyinstaller --onefile --windowed main.py

# 2. 签名应用
codesign -s - dist/SSH部署工具.app

# 3. 公证应用（需要 Apple 开发者账号）
xcrun notarytool submit SSH部署工具.dmg \
  --apple-id your-email@example.com \
  --password your-app-password \
  --team-id YOUR_TEAM_ID

# 4. 分发
# 上传到 App Store 或官方网站
```

---

## 🔐 签名和公证

### 为什么需要签名？
- 防止用户收到"无法打开"的警告
- 提高应用的信任度
- 某些 macOS 版本强制要求

### 简单签名
```bash
codesign -s - SSH部署工具.app
```

### 使用开发者证书签名
```bash
codesign -s "Developer ID Application" SSH部署工具.app
```

### 公证应用（需要 Apple 开发者账号）
```bash
xcrun notarytool submit SSH部署工具.dmg \
  --apple-id your-email@example.com \
  --password your-app-password \
  --team-id YOUR_TEAM_ID
```

---

## 📚 参考资源

- [Apple 官方 DMG 文档](https://developer.apple.com/library/archive/documentation/CoreFoundation/Conceptual/CFBundles/)
- [create-dmg GitHub](https://github.com/sindresorhus/create-dmg)
- [appdmg GitHub](https://github.com/LinusU/appdmg)
- [PyInstaller 文档](https://pyinstaller.org/)
- [macOS 代码签名指南](https://developer.apple.com/library/archive/documentation/Security/Conceptual/CodeSigningGuide/)

---

## 🎓 总结

| 需求 | 推荐方式 | 命令 |
|------|---------|------|
| 快速测试 | 方式一 | `bash build_dmg.sh simple` |
| 正式发布 | 方式二 | `bash build_dmg.sh create-dmg` |
| 最好体验 | 方式四 | `pyinstaller --onefile --windowed main.py` |
| 自动化 | 方式三 | `appdmg appdmg.json SSH部署工具.dmg` |

选择适合你的方式，开始打包吧！🚀

