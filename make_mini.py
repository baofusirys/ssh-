#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""超级迷你版修改脚本 - 所有东西都超级小！"""

def make_mini():
    # 读取文件
    with open('main.py', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 逐行修改
    for i, line in enumerate(lines):
        # 1. 修改窗口尺寸 - 超级小
        if 'self.setWindowTitle("🚀 SSH 部署工具 v3.0 - 多服务器版")' in line:
            lines[i] = '        self.setWindowTitle("SSH部署")\n'
        elif 'self.setWindowTitle("🚀 SSH 部署工具")' in line:
            lines[i] = '        self.setWindowTitle("SSH部署")\n'
        elif 'self.setGeometry(100, 100,' in line:
            lines[i] = '        self.setGeometry(100, 100, 750, 450)  # 超级迷你\n'
        
        # 2. 修改所有间距为1或2
        elif 'setSpacing(10)' in line or 'setSpacing(5)' in line or 'setSpacing(3)' in line:
            lines[i] = line.replace('setSpacing(10)', 'setSpacing(2)').replace('setSpacing(5)', 'setSpacing(2)').replace('setSpacing(3)', 'setSpacing(1)')
        elif 'setContentsMargins(' in line:
            lines[i] = line.split('setContentsMargins(')[0] + 'setContentsMargins(2, 2, 2, 2)\n'
        
        # 3. 修改所有字体为超小
        elif 'font-size: 14pt' in line or 'font-size: 11pt' in line or 'font-size: 10pt' in line or 'font-size: 9pt' in line:
            lines[i] = line.replace('14pt', '8pt').replace('11pt', '8pt').replace('10pt', '8pt').replace('9pt', '8pt')
        
        # 4. 修改所有padding为1-3
        elif 'padding: 10px' in line or 'padding: 8px' in line or 'padding: 5px' in line:
            lines[i] = line.replace('padding: 10px', 'padding: 2px').replace('padding: 8px', 'padding: 2px').replace('padding: 5px', 'padding: 2px')
        
        # 5. 修改按钮高度为超小
        elif '.setMinimumHeight(' in line:
            lines[i] = line.replace('setMinimumHeight(45)', 'setMinimumHeight(22)').replace('setMinimumHeight(35)', 'setMinimumHeight(22)').replace('setMinimumHeight(28)', 'setMinimumHeight(22)').replace('setMinimumHeight(32)', 'setMinimumHeight(22)')
        
        # 6. 修改按钮宽度
        elif '.setMinimumWidth(180)' in line or '.setMinimumWidth(150)' in line or '.setMinimumWidth(120)' in line:
            lines[i] = line.replace('setMinimumWidth(180)', 'setMinimumWidth(80)').replace('setMinimumWidth(150)', 'setMinimumWidth(80)').replace('setMinimumWidth(120)', 'setMinimumWidth(80)')
        
        # 7. 修改分割器大小 - 侧边栏更窄
        elif 'splitter.setSizes([' in line:
            lines[i] = '        splitter.setSizes([120, 630])  # 超窄侧边栏\n'
        
        # 8. 缩短所有按钮文字
        elif 'QPushButton("➕ 新建服务器")' in line:
            lines[i] = line.replace('➕ 新建服务器', '➕')
        elif 'QPushButton("✏️ 重命名")' in line:
            lines[i] = line.replace('✏️ 重命名', '✏️')
        elif 'QPushButton("❌ 关闭当前")' in line or 'QPushButton("❌ 删除当前")' in line:
            lines[i] = line.replace('❌ 关闭当前', '❌').replace('❌ 删除当前', '❌')
        elif 'QPushButton("💾 保存所有到配置库")' in line or 'QPushButton("💾 保存所有")' in line:
            lines[i] = line.replace('💾 保存所有到配置库', '💾').replace('💾 保存所有', '💾')
        elif 'QPushButton("💾 保存当前到配置库")' in line or 'QPushButton("💾 保存当前")' in line:
            lines[i] = line.replace('💾 保存当前到配置库', '💾当前').replace('💾 保存当前', '💾当前')
        elif 'QPushButton("🔄 刷新配置库")' in line or 'QPushButton("🔄 刷新")' in line:
            lines[i] = line.replace('🔄 刷新配置库', '🔄').replace('🔄 刷新', '🔄')
        elif 'QPushButton("🚀 开始部署")' in line:
            lines[i] = line.replace('🚀 开始部署', '🚀')
        elif 'QPushButton("⏹️ 停止部署")' in line:
            lines[i] = line.replace('⏹️ 停止部署', '⏹️')
        elif 'QPushButton("🗑️ 清空日志")' in line:
            lines[i] = line.replace('🗑️ 清空日志', '🗑️')
        elif 'QPushButton("📁 选择")' in line:
            lines[i] = line.replace('📁 选择', '📁')
        
        # 9. 修改侧边栏标题
        elif 'QLabel("📚 配置库")' in line:
            lines[i] = line.replace('📚 配置库', '📚')
        
        # 10. 修改border-radius为更小
        elif 'border-radius: 5px' in line or 'border-radius: 3px' in line:
            lines[i] = line.replace('border-radius: 5px', 'border-radius: 2px').replace('border-radius: 3px', 'border-radius: 2px')
    
    # 写回文件
    with open('main.py', 'w', encoding='utf-8') as f:
        f.writelines(lines)
    
    print('✅ 超级迷你版修改完成！')
    print('📏 窗口尺寸: 750x450 (超级小)')
    print('📐 侧边栏宽度: 120px (超窄)')
    print('🔤 字体大小: 8pt (超小)')
    print('📦 间距: 1-2px (超紧凑)')
    print('🔘 按钮高度: 22px (超矮)')
    print('📝 按钮文字: 只保留emoji (超简洁)')

if __name__ == '__main__':
    make_mini()

