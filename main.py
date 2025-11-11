import os
import subprocess
import paramiko
import json
import threading
import queue
from datetime import datetime
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QCheckBox, QTextEdit, QFileDialog,
    QMessageBox, QGroupBox, QFormLayout, QProgressBar,
    QTabWidget, QInputDialog, QListWidget, QListWidgetItem, QSplitter,
    QMenu, QLabel
)
from PyQt6.QtCore import QThread, pyqtSignal, Qt
from PyQt6.QtGui import QAction

# ========== 自定义消息框函数 ==========
def show_message_box(parent, msg_type, title, message):
    """显示自定义样式的消息框，按钮更大更易点击"""
    msg_box = QMessageBox(parent)
    msg_box.setWindowTitle(title)
    msg_box.setText(message)

    # 设置消息框类型
    if msg_type == "warning":
        msg_box.setIcon(QMessageBox.Icon.Warning)
    elif msg_type == "error":
        msg_box.setIcon(QMessageBox.Icon.Critical)
    elif msg_type == "info":
        msg_box.setIcon(QMessageBox.Icon.Information)
    elif msg_type == "question":
        msg_box.setIcon(QMessageBox.Icon.Question)
        msg_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
    else:
        msg_box.setIcon(QMessageBox.Icon.Information)

    # 自定义按钮样式 - 更大更易点击
    msg_box.setStyleSheet("""
        QMessageBox {
            font-size: 10pt;
            background-color: #ffffff;
        }
        QMessageBox QPushButton {
            min-width: 100px;
            min-height: 35px;
            font-size: 12pt;
            font-weight: bold;
            padding: 8px 20px;
            border-radius: 5px;
            background-color: #4CAF50;
            color: white;
            border: 2px solid #4CAF50;
        }
        QMessageBox QPushButton:hover {
            background-color: #45a049;
            border: 2px solid #45a049;
        }
        QMessageBox QPushButton:pressed {
            background-color: #3d8b40;
            border: 2px solid #3d8b40;
        }
        QMessageBox QPushButton:default {
            background-color: #2196F3;
            border: 2px solid #2196F3;
        }
        QMessageBox QPushButton:default:hover {
            background-color: #1976D2;
            border: 2px solid #1976D2;
        }
    """)

    # 设置最小尺寸确保对话框足够大
    msg_box.setMinimumWidth(400)

    if msg_type == "question":
        return msg_box.exec()
    else:
        msg_box.exec()
        return None

# ========== 配置管理 ==========
class ConfigManager:
    """配置文件管理器 - 支持多标签页和配置库"""

    def __init__(self):
        self.config_dir = Path.home() / ".sshupload"
        self.config_dir.mkdir(exist_ok=True)
        self.tabs_file = self.config_dir / "tabs.json"
        self.configs_file = self.config_dir / "configs.json"  # 配置库
        self.load_tabs()
        self.load_configs()

    def load_tabs(self):
        """加载当前打开的标签页"""
        if self.tabs_file.exists():
            try:
                with open(self.tabs_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.tabs = data.get('tabs', [])
                    self.active_tab = data.get('active_tab', 0)
            except:
                self.tabs = []
                self.active_tab = 0
        else:
            self.tabs = []
            self.active_tab = 0

    def save_tabs(self, tabs_data, active_tab=0):
        """保存当前打开的标签页"""
        try:
            data = {
                'tabs': tabs_data,
                'active_tab': active_tab,
                'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            with open(self.tabs_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存标签页失败: {e}")
            return False

    def load_configs(self):
        """加载配置库（所有保存的配置）"""
        if self.configs_file.exists():
            try:
                with open(self.configs_file, 'r', encoding='utf-8') as f:
                    self.configs = json.load(f)
            except:
                self.configs = []
        else:
            self.configs = []

    def save_configs(self):
        """保存配置库"""
        try:
            with open(self.configs_file, 'w', encoding='utf-8') as f:
                json.dump(self.configs, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存配置库失败: {e}")
            return False

    def add_config(self, config):
        """添加配置到配置库"""
        # 检查是否已存在同名配置
        for i, c in enumerate(self.configs):
            if c.get('tab_name') == config.get('tab_name'):
                # 更新现有配置
                self.configs[i] = config
                self.save_configs()
                return
        # 添加新配置
        self.configs.append(config)
        self.save_configs()

    def remove_config(self, tab_name):
        """从配置库删除配置"""
        self.configs = [c for c in self.configs if c.get('tab_name') != tab_name]
        self.save_configs()

    def get_config(self, tab_name):
        """获取指定配置"""
        for c in self.configs:
            if c.get('tab_name') == tab_name:
                return c
        return None

# ========== 工作线程 ==========
class DeployThread(QThread):
    log_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(bool, str)
    progress_signal = pyqtSignal(int)

    def __init__(self, local_dir, remote_dir, host, user, password, excludes, keep_tar):
        super().__init__()
        self.local_dir = local_dir
        self.remote_dir = remote_dir
        self.host = host
        self.user = user
        self.password = password
        self.excludes = excludes
        self.keep_tar = keep_tar
        self._stop_flag = False  # 停止标志
        self.local_process = None  # 本地进程引用
        self.ssh = None  # SSH 连接引用
        self.channel = None  # SSH 通道引用

    def stop(self):
        """停止部署"""
        self._stop_flag = True
        self.log_signal.emit("⚠️ 正在停止部署...")

        # 终止本地进程
        if self.local_process:
            try:
                self.local_process.terminate()
                self.local_process.wait(timeout=3)
            except:
                try:
                    self.local_process.kill()
                except:
                    pass

        # 关闭 SSH 通道和连接
        if self.channel:
            try:
                self.channel.close()
            except:
                pass

        if self.ssh:
            try:
                self.ssh.close()
            except:
                pass

    def run(self):
        try:
            if self._stop_flag:
                self.finished_signal.emit(False, "部署已取消")
                return

            if not os.path.exists(self.local_dir):
                self.finished_signal.emit(False, "本地目录不存在！")
                return

            self.log_signal.emit(f"📦 正在准备压缩 {self.local_dir} ...")
            self.progress_signal.emit(10)

            if self._stop_flag:
                self.finished_signal.emit(False, "部署已取消")
                return

            # 连接服务器
            self.ssh = paramiko.SSHClient()
            self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            self.ssh.connect(self.host, username=self.user, password=self.password)

            self.log_signal.emit(f"🔗 已连接到 {self.host}")
            self.progress_signal.emit(20)

            if self._stop_flag:
                self.ssh.close()
                self.finished_signal.emit(False, "部署已取消")
                return

            # 构建排除参数
            exclude_args = ""
            if self.excludes:
                for folder in self.excludes.split(','):
                    folder = folder.strip()
                    if folder:
                        exclude_args += f' --exclude="{folder}"'

            # 构建 tar 命令（添加 -v 显示详细信息）
            tar_cmd = f'tar -cvzf - {exclude_args} -C "{self.local_dir}" .'
            self.log_signal.emit(f"📦 压缩命令: {tar_cmd}")

            # 远程命令：清空目录并解压
            remote_cmd = f"rm -rf {self.remote_dir}/* && tar -xzf - -C {self.remote_dir}"

            self.log_signal.emit("⬆️ 正在上传并解压...")
            self.progress_signal.emit(40)

            if self._stop_flag:
                self.ssh.close()
                self.finished_signal.emit(False, "部署已取消")
                return

            # 本地执行 tar 压缩
            self.local_process = subprocess.Popen(
                tar_cmd,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )

            # 通过 SSH 执行远程命令并接收数据
            transport = self.ssh.get_transport()
            self.channel = transport.open_session()
            self.channel.exec_command(remote_cmd)

            # 启动线程读取 tar 的 stderr（文件列表输出）
            stderr_queue = queue.Queue()

            def read_stderr():
                """读取 tar 的 stderr 输出（文件列表）"""
                try:
                    for line in iter(self.local_process.stderr.readline, b''):
                        if line and not self._stop_flag:
                            stderr_queue.put(line.decode('utf-8', errors='ignore').strip())
                except:
                    pass

            stderr_thread = threading.Thread(target=read_stderr, daemon=True)
            stderr_thread.start()

            # 流式传输：边压缩边上传
            chunk_size = 1024 * 1024  # 1MB 每次
            total_sent = 0
            file_count = 0

            while True:
                # 检查停止标志
                if self._stop_flag:
                    self.log_signal.emit("⚠️ 部署已停止")
                    self.local_process.terminate()
                    self.channel.close()
                    self.ssh.close()
                    self.finished_signal.emit(False, "部署已停止")
                    return

                chunk = self.local_process.stdout.read(chunk_size)
                if not chunk:
                    break

                self.channel.sendall(chunk)
                total_sent += len(chunk)

                # 读取并显示正在处理的文件
                try:
                    while not stderr_queue.empty():
                        file_name = stderr_queue.get_nowait()
                        if file_name and not file_name.startswith('tar:'):
                            file_count += 1
                            # 每10个文件显示一次，避免日志刷屏
                            if file_count % 10 == 0:
                                self.log_signal.emit(f"  📄 已处理 {file_count} 个文件... 最新: {file_name[:50]}")
                except:
                    pass

                # 更新进度（40% - 80%）
                progress = min(80, 40 + int(total_sent / (1024 * 1024)))
                self.progress_signal.emit(progress)

            # 检查是否被停止
            if self._stop_flag:
                self.finished_signal.emit(False, "部署已停止")
                return

            # 关闭写入
            self.channel.shutdown_write()

            # 等待本地 tar 进程完成
            self.local_process.wait()
            if self.local_process.returncode != 0:
                # 读取剩余的错误信息
                remaining_stderr = self.local_process.stderr.read().decode('utf-8', errors='ignore')
                raise Exception(f"本地压缩失败: {remaining_stderr}")

            self.log_signal.emit(f"✅ 共处理 {file_count} 个文件")

            # 等待远程命令完成
            exit_status = self.channel.recv_exit_status()

            if exit_status != 0:
                error_msg = self.channel.recv_stderr(1024).decode('utf-8', errors='ignore')
                raise Exception(f"远程命令执行失败: {error_msg}")

            self.log_signal.emit("✅ 上传并解压完成")
            self.progress_signal.emit(85)

            self.channel.close()
            self.ssh.close()

            self.log_signal.emit("✅ 远程部署完成")
            self.progress_signal.emit(100)
            self.finished_signal.emit(True, "部署完成！")

        except Exception as e:
            if not self._stop_flag:
                self.log_signal.emit(f"❌ 错误: {e}")
                self.finished_signal.emit(False, str(e))
            else:
                self.finished_signal.emit(False, "部署已停止")

# ========== 单个服务器标签页 ==========
class ServerTab(QWidget):
    """单个服务器配置标签页"""

    def __init__(self, tab_name="服务器", parent=None):
        super().__init__(parent)
        self.tab_name = tab_name
        self.deploy_thread = None
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(2, 2, 2, 2)

        # ========== 配置区域 ==========
        config_group = QGroupBox("📋 部署配置")
        config_layout = QFormLayout()
        config_layout.setSpacing(6)  # 减小表单行间距

        # 本地目录
        local_layout = QHBoxLayout()
        self.local_entry = QLineEdit()
        self.local_entry.setPlaceholderText("选择要部署的本地目录...")
        local_btn = QPushButton("📁 浏览")
        local_btn.clicked.connect(self.select_folder)
        local_btn.setMaximumWidth(100)
        local_layout.addWidget(self.local_entry)
        local_layout.addWidget(local_btn)
        config_layout.addRow("本地目录：", local_layout)

        # 远程目录
        self.remote_entry = QLineEdit()
        self.remote_entry.setPlaceholderText("/path/to/remote/dir")
        config_layout.addRow("远程目录：", self.remote_entry)

        # 服务器 IP
        self.ip_entry = QLineEdit()
        self.ip_entry.setPlaceholderText("192.168.1.100")
        config_layout.addRow("服务器 IP：", self.ip_entry)

        # 用户名
        self.user_entry = QLineEdit()
        self.user_entry.setPlaceholderText("root")
        config_layout.addRow("用户名：", self.user_entry)

        # 密码
        self.pass_entry = QLineEdit()
        self.pass_entry.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_entry.setPlaceholderText("SSH密码")
        config_layout.addRow("密码：", self.pass_entry)

        # 排除文件夹
        self.exclude_entry = QLineEdit()
        self.exclude_entry.setPlaceholderText("node_modules,.git,dist")
        config_layout.addRow("排除文件夹（用,分隔）：", self.exclude_entry)

        # 保留压缩包
        self.keep_tar_var = QCheckBox("保留压缩包（不删除）")
        config_layout.addRow("", self.keep_tar_var)

        config_group.setLayout(config_layout)
        main_layout.addWidget(config_group)

        # ========== 进度条 ==========
        self.progress_bar = QProgressBar()
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #ddd;
                border-radius: 2px;
                text-align: center;
                height: 18px;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
            }
        """)
        main_layout.addWidget(self.progress_bar)

        # ========== 日志区域 ==========
        log_group = QGroupBox("📝 日志输出")
        log_layout = QVBoxLayout()
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setStyleSheet("""
            QTextEdit {
                background-color: #f5f5f5;
                border: 1px solid #ddd;
                border-radius: 2px;
                padding: 2px;
                font-family: 'Courier New';
                font-size: 8pt;
            }
        """)
        log_layout.addWidget(self.log)
        log_group.setLayout(log_layout)
        main_layout.addWidget(log_group)

        # ========== 按钮区域 ==========
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.deploy_btn = QPushButton("🚀")
        self.deploy_btn.setToolTip("开始部署到远程服务器")
        self.deploy_btn.setMinimumWidth(80)
        self.deploy_btn.setMinimumHeight(20)
        self.deploy_btn.clicked.connect(self.start_deploy)
        button_layout.addWidget(self.deploy_btn)

        self.stop_btn = QPushButton("⏹️")
        self.stop_btn.setToolTip("停止当前部署任务")
        self.stop_btn.setMinimumWidth(80)
        self.stop_btn.setMinimumHeight(20)
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self.stop_deploy)
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        button_layout.addWidget(self.stop_btn)

        clear_btn = QPushButton("🗑️")
        clear_btn.setToolTip("清空日志内容")
        clear_btn.setMinimumWidth(80)
        clear_btn.setMinimumHeight(20)
        clear_btn.clicked.connect(self.clear_log)
        button_layout.addWidget(clear_btn)

        main_layout.addLayout(button_layout)

    def select_folder(self):
        """选择本地文件夹"""
        folder = QFileDialog.getExistingDirectory(self, "选择要部署的文件夹")
        if folder:
            self.local_entry.setText(folder)

    def start_deploy(self):
        """开始部署"""
        local_dir = self.local_entry.text().strip()
        remote_dir = self.remote_entry.text().strip()
        host = self.ip_entry.text().strip()
        user = self.user_entry.text().strip()
        password = self.pass_entry.text()
        excludes = self.exclude_entry.text().strip()
        keep_tar = self.keep_tar_var.isChecked()

        if not all([local_dir, remote_dir, host, user, password]):
            show_message_box(self, "warning", "警告", "请填写所有必需字段！")
            return

        self.deploy_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.progress_bar.setValue(0)
        self.log.clear()

        self.deploy_thread = DeployThread(
            local_dir, remote_dir, host, user, password, excludes, keep_tar
        )
        self.deploy_thread.log_signal.connect(self.append_log)
        self.deploy_thread.progress_signal.connect(self.progress_bar.setValue)
        self.deploy_thread.finished_signal.connect(self.deploy_finished)
        self.deploy_thread.start()

    def stop_deploy(self):
        """停止部署"""
        if self.deploy_thread and self.deploy_thread.isRunning():
            reply = show_message_box(
                self, "question", "确认停止",
                "确定要停止当前部署吗？"
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.deploy_thread.stop()
                self.stop_btn.setEnabled(False)

    def append_log(self, message):
        """添加日志"""
        self.log.append(message)

    def clear_log(self):
        """清空日志"""
        self.log.clear()

    def deploy_finished(self, success, message):
        """部署完成"""
        self.deploy_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        if success:
            show_message_box(self, "info", "成功", message)
        else:
            if message != "部署已停止":
                show_message_box(self, "error", "失败", message)

    def get_config(self):
        """获取当前配置"""
        return {
            'tab_name': self.tab_name,
            'local_dir': self.local_entry.text(),
            'remote_dir': self.remote_entry.text(),
            'host': self.ip_entry.text(),
            'user': self.user_entry.text(),
            'password': self.pass_entry.text(),
            'excludes': self.exclude_entry.text(),
            'keep_tar': self.keep_tar_var.isChecked()
        }

    def set_config(self, config):
        """设置配置"""
        self.tab_name = config.get('tab_name', '服务器')
        self.local_entry.setText(config.get('local_dir', ''))
        self.remote_entry.setText(config.get('remote_dir', ''))
        self.ip_entry.setText(config.get('host', ''))
        self.user_entry.setText(config.get('user', ''))
        self.pass_entry.setText(config.get('password', ''))
        self.exclude_entry.setText(config.get('excludes', ''))
        self.keep_tar_var.setChecked(config.get('keep_tar', False))

# ========== 主应用 ==========
class DeployApp(QMainWindow):
    """主应用窗口 - 多服务器标签页版本"""

    def __init__(self):
        super().__init__()
        self.config_manager = ConfigManager()
        self.init_ui()
        self.load_all_tabs()

    def init_ui(self):
        self.setWindowTitle("SSH部署")
        self.setGeometry(100, 100, 800, 500)  # 调整窗口大小
        self.setStyleSheet(self.get_stylesheet())

        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)  # 改为水平布局
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(2, 2, 2, 2)

        # ========== 创建分割器（侧边栏 + 主区域） ==========
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # ========== 左侧边栏 ==========
        sidebar_widget = QWidget()
        sidebar_layout = QVBoxLayout(sidebar_widget)
        sidebar_layout.setSpacing(1)
        sidebar_layout.setContentsMargins(2, 2, 2, 2)

        # 侧边栏标题
        sidebar_title = QLabel("📚")
        sidebar_title.setStyleSheet("""
            QLabel {
                font-size: 8pt;
                font-weight: bold;
                padding: 2px;
                background-color: #4CAF50;
                color: white;
                border-radius: 2px;
            }
        """)
        sidebar_layout.addWidget(sidebar_title)

        # 配置列表
        self.config_list = QListWidget()
        self.config_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.config_list.customContextMenuRequested.connect(self.show_config_context_menu)
        self.config_list.itemDoubleClicked.connect(self.open_config_from_sidebar)
        self.config_list.setStyleSheet("""
            QListWidget {
                border: 1px solid #ddd;
                border-radius: 2px;
                background-color: white;
                font-size: 8pt;
                padding: 3px;
            }
            QListWidget::item {
                padding: 2px;
                border-bottom: 1px solid #eee;
            }
            QListWidget::item:hover {
                background-color: #e8f5e9;
            }
            QListWidget::item:selected {
                background-color: #4CAF50;
                color: white;
            }
        """)
        sidebar_layout.addWidget(self.config_list)

        # 侧边栏按钮
        sidebar_btn_layout = QVBoxLayout()

        save_to_lib_btn = QPushButton("💾当前")
        save_to_lib_btn.setToolTip("保存当前标签页到配置库")
        save_to_lib_btn.clicked.connect(self.save_current_to_library)
        sidebar_btn_layout.addWidget(save_to_lib_btn)

        refresh_btn = QPushButton("🔄")
        refresh_btn.setToolTip("刷新配置库列表")
        refresh_btn.clicked.connect(self.refresh_config_list)
        sidebar_btn_layout.addWidget(refresh_btn)

        sidebar_layout.addLayout(sidebar_btn_layout)

        splitter.addWidget(sidebar_widget)

        # ========== 右侧主区域 ==========
        main_area_widget = QWidget()
        main_area_layout = QVBoxLayout(main_area_widget)
        main_area_layout.setSpacing(2)
        main_area_layout.setContentsMargins(2, 2, 2, 2)

        # ========== 工具栏 ==========
        toolbar_layout = QHBoxLayout()

        add_btn = QPushButton("➕")
        add_btn.setToolTip("新建服务器标签页")
        add_btn.setMinimumHeight(20)
        add_btn.clicked.connect(lambda: self.add_new_tab())
        toolbar_layout.addWidget(add_btn)

        rename_btn = QPushButton("✏️")
        rename_btn.setToolTip("重命名当前标签页")
        rename_btn.setMinimumHeight(20)
        rename_btn.clicked.connect(self.rename_current_tab)
        toolbar_layout.addWidget(rename_btn)

        remove_btn = QPushButton("❌")
        remove_btn.setToolTip("关闭当前标签页")
        remove_btn.setMinimumHeight(20)
        remove_btn.clicked.connect(self.remove_current_tab)
        toolbar_layout.addWidget(remove_btn)

        toolbar_layout.addStretch()

        save_all_btn = QPushButton("💾")
        save_all_btn.setToolTip("保存所有标签页到配置库")
        save_all_btn.setMinimumHeight(20)
        save_all_btn.setMinimumWidth(80)
        save_all_btn.clicked.connect(self.save_all_to_library)
        toolbar_layout.addWidget(save_all_btn)

        main_area_layout.addLayout(toolbar_layout)

        # ========== 标签页容器 ==========
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.tabCloseRequested.connect(self.close_tab)

        # 启用标签页拖拽移动
        self.tab_widget.setMovable(True)

        self.tab_widget.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #ddd;
                border-radius: 2px;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #f0f0f0;
                border: 1px solid #ddd;
                border-bottom: none;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
                padding: 2px 15px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: white;
                border-bottom: 1px solid white;
            }
            QTabBar::tab:hover {
                background-color: #e0e0e0;
            }
        """)
        main_area_layout.addWidget(self.tab_widget)

        # 将主区域添加到分割器
        splitter.addWidget(main_area_widget)

        # 设置分割器初始大小比例（侧边栏:主区域 = 1:4）
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 4)
        splitter.setSizes([100, 500])  # 更窄的侧边栏

        # 将分割器添加到主布局
        main_layout.addWidget(splitter)

        # 加载配置库列表
        self.refresh_config_list()

    def add_new_tab(self, tab_name=None):
        """添加新标签页"""
        if tab_name is None:
            tab_name, ok = QInputDialog.getText(
                self, "新建服务器", "请输入服务器名称:",
                text=f"服务器 {self.tab_widget.count() + 1}"
            )
            if not ok or not tab_name:
                return

        new_tab = ServerTab(tab_name, self)
        self.tab_widget.addTab(new_tab, tab_name)
        self.tab_widget.setCurrentWidget(new_tab)

    def rename_current_tab(self):
        """重命名当前标签页"""
        current_index = self.tab_widget.currentIndex()
        if current_index < 0:
            return

        current_name = self.tab_widget.tabText(current_index)
        new_name, ok = QInputDialog.getText(
            self, "重命名", "请输入新名称:", text=current_name
        )
        if ok and new_name:
            self.tab_widget.setTabText(current_index, new_name)
            current_tab = self.tab_widget.currentWidget()
            if isinstance(current_tab, ServerTab):
                current_tab.tab_name = new_name

    def remove_current_tab(self):
        """删除当前标签页"""
        current_index = self.tab_widget.currentIndex()
        if current_index < 0:
            return

        if self.tab_widget.count() == 1:
            show_message_box(self, "warning", "警告", "至少需要保留一个标签页！")
            return

        reply = show_message_box(
            self, "question", "确认删除",
            f"确定要删除标签页 '{self.tab_widget.tabText(current_index)}' 吗？"
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.tab_widget.removeTab(current_index)

    def close_tab(self, index):
        """关闭标签页（点击 X 按钮）"""
        if self.tab_widget.count() == 1:
            show_message_box(self, "warning", "警告", "至少需要保留一个标签页！")
            return

        self.tab_widget.removeTab(index)

    def load_all_tabs(self):
        """加载所有标签页配置"""
        if not self.config_manager.tabs:
            # 没有保存的配置，创建默认标签页
            self.add_new_tab("服务器 1")
            return

        # 清空现有标签页
        while self.tab_widget.count() > 0:
            self.tab_widget.removeTab(0)

        # 加载保存的标签页
        for tab_config in self.config_manager.tabs:
            tab_name = tab_config.get('tab_name', '服务器')
            new_tab = ServerTab(tab_name, self)
            new_tab.set_config(tab_config)
            self.tab_widget.addTab(new_tab, tab_name)

        # 恢复上次激活的标签页
        if 0 <= self.config_manager.active_tab < self.tab_widget.count():
            self.tab_widget.setCurrentIndex(self.config_manager.active_tab)

    def refresh_config_list(self):
        """刷新配置库列表"""
        self.config_list.clear()
        for config in self.config_manager.configs:
            tab_name = config.get('tab_name', '未命名')
            host = config.get('host', '')
            item = QListWidgetItem(f"🖥️ {tab_name}\n   {host}")
            item.setData(Qt.ItemDataRole.UserRole, tab_name)
            self.config_list.addItem(item)

    def open_config_from_sidebar(self, item):
        """从侧边栏双击打开配置"""
        tab_name = item.data(Qt.ItemDataRole.UserRole)
        config = self.config_manager.get_config(tab_name)

        if config:
            # 检查是否已经打开
            for i in range(self.tab_widget.count()):
                if self.tab_widget.tabText(i) == tab_name:
                    self.tab_widget.setCurrentIndex(i)
                    return

            # 创建新标签页并加载配置
            new_tab = ServerTab(tab_name, self)
            new_tab.set_config(config)
            self.tab_widget.addTab(new_tab, tab_name)
            self.tab_widget.setCurrentWidget(new_tab)

    def show_config_context_menu(self, position):
        """显示配置右键菜单"""
        item = self.config_list.itemAt(position)
        if not item:
            return

        menu = QMenu(self)

        open_action = QAction("📂 打开", self)
        open_action.triggered.connect(lambda: self.open_config_from_sidebar(item))
        menu.addAction(open_action)

        menu.addSeparator()

        delete_action = QAction("🗑️ 从配置库删除", self)
        delete_action.triggered.connect(lambda: self.delete_config_from_library(item))
        menu.addAction(delete_action)

        menu.exec(self.config_list.mapToGlobal(position))

    def delete_config_from_library(self, item):
        """从配置库删除配置"""
        tab_name = item.data(Qt.ItemDataRole.UserRole)

        reply = show_message_box(
            self, "question", "确认删除",
            f"确定要从配置库删除 '{tab_name}' 吗？\n这不会关闭已打开的标签页。"
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.config_manager.remove_config(tab_name)
            self.refresh_config_list()
            show_message_box(self, "info", "成功", f"已从配置库删除 '{tab_name}'")

    def save_current_to_library(self):
        """保存当前标签页到配置库"""
        current_index = self.tab_widget.currentIndex()
        if current_index < 0:
            show_message_box(self, "warning", "警告", "没有打开的标签页！")
            return

        tab = self.tab_widget.currentWidget()
        if isinstance(tab, ServerTab):
            config = tab.get_config()
            config['tab_name'] = self.tab_widget.tabText(current_index)
            self.config_manager.add_config(config)
            self.refresh_config_list()
            show_message_box(self, "info", "成功", f"已保存 '{config['tab_name']}' 到配置库")

    def save_all_to_library(self):
        """保存所有标签页到配置库"""
        if self.tab_widget.count() == 0:
            show_message_box(self, "warning", "警告", "没有打开的标签页！")
            return

        count = 0
        for i in range(self.tab_widget.count()):
            tab = self.tab_widget.widget(i)
            if isinstance(tab, ServerTab):
                config = tab.get_config()
                config['tab_name'] = self.tab_widget.tabText(i)
                self.config_manager.add_config(config)
                count += 1

        self.refresh_config_list()
        show_message_box(self, "info", "成功", f"已保存 {count} 个配置到配置库")

    def closeEvent(self, event):
        """关闭窗口时自动保存所有标签页"""
        tabs_data = []
        for i in range(self.tab_widget.count()):
            tab = self.tab_widget.widget(i)
            if isinstance(tab, ServerTab):
                config = tab.get_config()
                config['tab_name'] = self.tab_widget.tabText(i)
                tabs_data.append(config)

        active_tab = self.tab_widget.currentIndex()
        self.config_manager.save_tabs(tabs_data, active_tab)
        event.accept()

    def get_stylesheet(self):
        """应用样式表"""
        return """
        QMainWindow {
            background-color: #ffffff;
        }
        QPushButton {
            background-color: #4CAF50;
            color: white;
            border: none;
            border-radius: 2px;
            padding: 2px 15px;
            font-size: 8pt;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #45a049;
        }
        QPushButton:pressed {
            background-color: #3d8b40;
        }
        QPushButton:disabled {
            background-color: #cccccc;
            color: #666666;
        }
        QLineEdit {
            border: 1px solid #ddd;
            border-radius: 3px;
            padding: 6px 10px;
            font-size: 13pt;
            min-height: 20px;
            min-width: 200px;
            background-color: #ffffff;
        }
        QLineEdit:focus {
            border: 2px solid #4CAF50;
            background-color: #f0fff0;
        }
        QGroupBox {
            font-weight: bold;
            border: 2px solid #4CAF50;
            border-radius: 8px;
            margin-top: 10px;
            padding-top: 10px;
            font-size: 8pt;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px;
        }
        QCheckBox {
            font-size: 10pt;
        }
        QLabel {
            font-size: 10pt;
        }
        QFormLayout {
            spacing: 10px;
        }
        """

# ========== 主函数 ==========
if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    window = DeployApp()
    window.show()
    sys.exit(app.exec())