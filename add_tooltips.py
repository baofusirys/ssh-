#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""添加工具提示（ToolTip）脚本"""

def add_tooltips():
    # 读取文件
    with open('main.py', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 需要添加tooltip的按钮映射
    tooltips = {
        'add_btn = QPushButton("➕")': '        add_btn.setToolTip("新建服务器标签页")\n',
        'rename_btn = QPushButton("✏️")': '        rename_btn.setToolTip("重命名当前标签页")\n',
        'remove_btn = QPushButton("❌")': '        remove_btn.setToolTip("关闭当前标签页")\n',
        'save_all_btn = QPushButton("💾")': '        save_all_btn.setToolTip("保存所有标签页到配置库")\n',
        'save_to_lib_btn = QPushButton("💾当前")': '        save_to_lib_btn.setToolTip("保存当前标签页到配置库")\n',
        'refresh_btn = QPushButton("🔄")': '        refresh_btn.setToolTip("刷新配置库列表")\n',
        'self.deploy_btn = QPushButton("🚀")': '        self.deploy_btn.setToolTip("开始部署到远程服务器")\n',
        'self.stop_btn = QPushButton("⏹️")': '        self.stop_btn.setToolTip("停止当前部署任务")\n',
        'clear_btn = QPushButton("🗑️")': '        clear_btn.setToolTip("清空日志内容")\n',
        'local_btn = QPushButton("📁")': '        local_btn.setToolTip("选择本地目录")\n',
    }
    
    # 逐行检查并添加tooltip
    new_lines = []
    i = 0
    while i < len(lines):
        new_lines.append(lines[i])
        
        # 检查是否需要添加tooltip
        for btn_pattern, tooltip_line in tooltips.items():
            if btn_pattern in lines[i]:
                # 检查下一行是否已经有tooltip
                if i + 1 < len(lines) and 'setToolTip' not in lines[i + 1]:
                    new_lines.append(tooltip_line)
                break
        
        i += 1
    
    # 写回文件
    with open('main.py', 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    
    print('✅ 工具提示添加完成！')
    print('🖱️ 鼠标悬停在按钮上会显示完整说明：')
    print('   ➕ → "新建服务器标签页"')
    print('   ✏️ → "重命名当前标签页"')
    print('   ❌ → "关闭当前标签页"')
    print('   💾 → "保存所有标签页到配置库"')
    print('   💾当前 → "保存当前标签页到配置库"')
    print('   🔄 → "刷新配置库列表"')
    print('   🚀 → "开始部署到远程服务器"')
    print('   ⏹️ → "停止当前部署任务"')
    print('   🗑️ → "清空日志内容"')
    print('   📁 → "选择本地目录"')

if __name__ == '__main__':
    add_tooltips()

