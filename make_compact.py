#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""紧凑版修改脚本"""

import re

def make_compact():
    # 读取文件
    with open('main.py', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 逐行修改
    for i, line in enumerate(lines):
        # 1. 修改窗口尺寸和标题
        if 'self.setWindowTitle("🚀 SSH 部署工具 v3.0 - 多服务器版")' in line:
            lines[i] = '        self.setWindowTitle("🚀 SSH 部署工具")\n'
        elif 'self.setGeometry(100, 100, 1200, 700)' in line:
            lines[i] = '        self.setGeometry(100, 100, 900, 550)  # 紧凑尺寸\n'
        
        # 2. 修改侧边栏间距
        elif 'sidebar_layout.setSpacing(5)' in line:
            lines[i] = '        sidebar_layout.setSpacing(3)\n'
        elif 'sidebar_layout.setContentsMargins(5, 5, 5, 5)' in line:
            lines[i] = '        sidebar_layout.setContentsMargins(3, 3, 3, 3)\n'
        
        # 3. 修改侧边栏标题字体
        elif 'font-size: 14pt;' in line and 'QLabel' in lines[i-1]:
            lines[i] = '                font-size: 10pt;\n'
        elif 'padding: 10px;' in line and 'QLabel' in lines[i-2]:
            lines[i] = '                padding: 5px;\n'
        
        # 4. 修改配置列表字体和间距
        elif 'font-size: 11pt;' in line and 'QListWidget' in lines[i-4]:
            lines[i] = '                font-size: 9pt;\n'
        elif 'padding: 5px;' in line and 'QListWidget' in lines[i-5]:
            lines[i] = '                padding: 3px;\n'
        elif 'padding: 8px;' in line and 'QListWidget::item' in lines[i-1]:
            lines[i] = '                padding: 5px;\n'
        
        # 5. 修改按钮高度
        elif '.setMinimumHeight(35)' in line:
            lines[i] = line.replace('35', '28')
        elif '.setMinimumHeight(45)' in line:
            lines[i] = line.replace('45', '32')
        
        # 6. 修改主区域间距
        elif 'main_area_layout.setSpacing(10)' in line:
            lines[i] = '        main_area_layout.setSpacing(5)\n'
        elif 'main_area_layout.setContentsMargins(10, 10, 10, 10)' in line:
            lines[i] = '        main_area_layout.setContentsMargins(5, 5, 5, 5)\n'
        
        # 7. 修改分割器大小
        elif 'splitter.setSizes([250, 750])' in line:
            lines[i] = '        splitter.setSizes([180, 720])\n'
        
        # 8. 修改按钮文字（缩短）
        elif 'save_to_lib_btn = QPushButton("💾 保存当前到配置库")' in line:
            lines[i] = '        save_to_lib_btn = QPushButton("💾 保存当前")\n'
        elif 'refresh_btn = QPushButton("🔄 刷新配置库")' in line:
            lines[i] = '        refresh_btn = QPushButton("🔄 刷新")\n'
        elif 'save_all_btn = QPushButton("💾 保存所有到配置库")' in line:
            lines[i] = '        save_all_btn = QPushButton("💾 保存所有")\n'
        elif 'save_all_btn.setMinimumWidth(180)' in line:
            lines[i] = '        save_all_btn.setMinimumWidth(120)\n'
    
    # 写回文件
    with open('main.py', 'w', encoding='utf-8') as f:
        f.writelines(lines)
    
    print('✅ 紧凑版修改完成！')
    print('📏 窗口尺寸: 1200x700 -> 900x550')
    print('📐 侧边栏宽度: 250px -> 180px')
    print('🔤 字体大小: 减小')
    print('📦 间距: 减小')
    print('🔘 按钮: 更紧凑')

if __name__ == '__main__':
    make_compact()

