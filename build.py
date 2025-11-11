#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
SSH 部署工具 - 打包脚本
自动将 main.py 打包成独立的 Windows exe 可执行文件
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_dependencies():
    """检查必要的依赖"""
    print("🔍 检查依赖...")
    
    try:
        import PyInstaller
        print("✅ PyInstaller 已安装")
    except ImportError:
        print("❌ PyInstaller 未安装")
        print("正在安装 PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✅ PyInstaller 安装完成")
    
    # 检查其他依赖
    try:
        import paramiko
        import PyQt6
        print("✅ 核心依赖已安装 (paramiko, PyQt6)")
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("正在安装依赖...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ 依赖安装完成")

def convert_svg_to_ico():
    """将 SVG 图标转换为 ICO 格式"""
    print("\n🎨 转换图标格式...")
    
    svg_path = Path("icon.svg")
    ico_path = Path("icon.ico")
    
    if not svg_path.exists():
        print("❌ icon.svg 不存在")
        return None
    
    try:
        # 尝试使用 cairosvg + PIL
        try:
            import cairosvg
            from PIL import Image
            import io
            
            # SVG -> PNG (多个尺寸)
            sizes = [256, 128, 64, 48, 32, 16]
            images = []
            
            for size in sizes:
                png_data = cairosvg.svg2png(
                    url=str(svg_path),
                    output_width=size,
                    output_height=size
                )
                img = Image.open(io.BytesIO(png_data))
                images.append(img)
            
            # 保存为 ICO（包含多个尺寸）
            images[0].save(
                str(ico_path),
                format='ICO',
                sizes=[(img.width, img.height) for img in images],
                append_images=images[1:]
            )
            
            print(f"✅ 图标已转换: {ico_path}")
            return str(ico_path)
            
        except ImportError:
            print("⚠️  cairosvg 或 Pillow 未安装，尝试使用在线转换...")
            
            # 备选方案：使用 Pillow 直接从 SVG（需要 librsvg）
            try:
                from PIL import Image
                
                # 这需要系统安装了 librsvg
                img = Image.open(svg_path)
                img.save(ico_path, format='ICO', sizes=[(256, 256)])
                print(f"✅ 图标已转换: {ico_path}")
                return str(ico_path)
            except Exception as e:
                print(f"⚠️  无法自动转换 SVG: {e}")
                print("提示：你可以手动使用在线工具转换 icon.svg 为 icon.ico")
                print("推荐工具: https://convertio.co/zh/svg-ico/")
                return None
    
    except Exception as e:
        print(f"❌ 图标转换失败: {e}")
        return None

def install_icon_converter():
    """安装图标转换所需的库"""
    print("\n📦 安装图标转换工具...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "cairosvg", "pillow"])
        print("✅ 图标转换工具安装完成")
        return True
    except Exception as e:
        print(f"⚠️  安装失败: {e}")
        print("你可以手动转换 SVG 为 ICO 格式")
        return False

def clean_build_dirs():
    """清理之前的构建目录"""
    print("\n🧹 清理旧的构建文件...")
    
    dirs_to_clean = ['build', 'dist', '__pycache__']
    files_to_clean = ['*.spec']
    
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"  已删除: {dir_name}/")
    
    for pattern in files_to_clean:
        import glob
        for file in glob.glob(pattern):
            os.remove(file)
            print(f"  已删除: {file}")
    
    print("✅ 清理完成")

def build_exe(icon_path=None):
    """使用 PyInstaller 打包"""
    print("\n🚀 开始打包...")
    
    # PyInstaller 参数（使用 python -m 方式调用）
    cmd = [
        sys.executable,           # 使用当前 Python 解释器
        '-m',
        'PyInstaller',
        '--onefile',              # 打包成单个文件
        '--windowed',             # 无控制台窗口（GUI 应用）
        '--name=SSH部署工具',      # 输出文件名
        '--clean',                # 清理临时文件
        '--noconfirm',            # 覆盖输出目录
    ]
    
    # 添加图标
    if icon_path and os.path.exists(icon_path):
        cmd.append(f'--icon={icon_path}')
        print(f"  使用图标: {icon_path}")
    else:
        print("  ⚠️  未指定图标")
    
    # 添加隐藏导入（避免打包遗漏）
    hidden_imports = [
        'paramiko',
        'PyQt6.QtCore',
        'PyQt6.QtWidgets',
        'PyQt6.QtGui',
    ]
    for module in hidden_imports:
        cmd.append(f'--hidden-import={module}')
    
    # 主程序
    cmd.append('main.py')
    
    print(f"  执行命令: {' '.join(cmd)}")
    
    try:
        subprocess.check_call(cmd)
        print("\n✅ 打包成功！")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ 打包失败: {e}")
        return False

def show_result():
    """显示打包结果"""
    exe_path = Path("dist") / "SSH部署工具.exe"
    
    if exe_path.exists():
        size_mb = exe_path.stat().st_size / (1024 * 1024)
        print("\n" + "="*60)
        print("🎉 打包完成！")
        print("="*60)
        print(f"📦 可执行文件: {exe_path.absolute()}")
        print(f"📊 文件大小: {size_mb:.2f} MB")
        print("\n使用说明:")
        print("  1. 双击运行 'SSH部署工具.exe'")
        print("  2. 可以将 exe 文件复制到任何位置独立运行")
        print("  3. 无需安装 Python 环境")
        print("="*60)
    else:
        print("\n❌ 未找到生成的 exe 文件")

def main():
    """主流程"""
    print("="*60)
    print("🚀 SSH 部署工具 - 自动打包脚本")
    print("="*60)
    
    # 1. 检查依赖
    check_dependencies()
    
    # 2. 转换图标
    icon_path = None
    if Path("icon.svg").exists():
        # 先尝试安装转换工具
        if install_icon_converter():
            icon_path = convert_svg_to_ico()
    
    # 如果已经有 ico 文件，直接使用
    if not icon_path and Path("icon.ico").exists():
        icon_path = "icon.ico"
        print(f"✅ 使用现有图标: {icon_path}")
    
    # 3. 清理旧文件
    clean_build_dirs()
    
    # 4. 打包
    success = build_exe(icon_path)
    
    # 5. 显示结果
    if success:
        show_result()
    else:
        print("\n打包失败，请检查错误信息")
        sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

