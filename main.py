# -*- coding: utf-8 -*-

import os
import shutil
import subprocess
import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)


class GitTutorialApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Git & SSH 一站式配置工具")
        self.resize(980, 760)

        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)

        self.log_browser = QTextBrowser()
        self.log_browser.setMinimumHeight(260)

        self.repo_path_input = QLineEdit()
        self.repo_path_input.setPlaceholderText("选择或输入本地项目目录")

        repo_row = QHBoxLayout()
        self.choose_repo_btn = QPushButton("选择项目目录")
        self.choose_repo_btn.clicked.connect(self.choose_repo)
        repo_row.addWidget(self.repo_path_input, 1)
        repo_row.addWidget(self.choose_repo_btn)

        layout.addLayout(repo_row)

        layout.addWidget(self._build_ssh_group())
        layout.addWidget(self._build_git_config_group())
        layout.addWidget(self._build_git_basic_group())
        layout.addWidget(self._build_git_advanced_group())
        layout.addWidget(QLabel("执行日志"))
        layout.addWidget(self.log_browser, 1)

    def _build_ssh_group(self):
        group = QGroupBox("一、SSH 密钥配置")
        layout = QVBoxLayout(group)

        self.key_email_input = QLineEdit()
        self.key_email_input.setPlaceholderText("GitHub 邮箱，例如 xxxx@gmail.com")

        self.key_name_input = QLineEdit()
        self.key_name_input.setPlaceholderText("密钥名称，例如 id_xxxx")
        self.key_name_input.setText("id_guoxiao8059")

        row = QHBoxLayout()
        self.gen_key_btn = QPushButton("生成 SSH 密钥")
        self.gen_key_btn.clicked.connect(self.generate_ssh_key)

        self.show_pub_key_btn = QPushButton("查看公钥")
        self.show_pub_key_btn.clicked.connect(self.show_public_key)

        self.test_github_btn = QPushButton("测试 GitHub SSH")
        self.test_github_btn.clicked.connect(self.test_github_ssh)

        row.addWidget(self.gen_key_btn)
        row.addWidget(self.show_pub_key_btn)
        row.addWidget(self.test_github_btn)

        layout.addWidget(QLabel("生成后，把公钥复制到 GitHub → Settings → SSH and GPG keys。"))
        layout.addWidget(self.key_email_input)
        layout.addWidget(self.key_name_input)
        layout.addLayout(row)

        return group

    def _build_git_config_group(self):
        group = QGroupBox("二、Git 用户信息")
        layout = QVBoxLayout(group)

        self.git_name_input = QLineEdit()
        self.git_name_input.setPlaceholderText("Git 用户名，例如 郭萧")
        self.git_name_input.setText("郭萧")

        self.git_email_input = QLineEdit()
        self.git_email_input.setPlaceholderText("Git 邮箱，例如 guoxiao.8059@gmail.com")
        self.git_email_input.setText("guoxiao.8059@gmail.com")

        row = QHBoxLayout()
        self.git_config_btn = QPushButton("设置全局 Git 用户信息")
        self.git_config_btn.clicked.connect(self.configure_git)

        self.show_git_config_btn = QPushButton("查看 Git 配置")
        self.show_git_config_btn.clicked.connect(self.show_git_config)

        row.addWidget(self.git_config_btn)
        row.addWidget(self.show_git_config_btn)

        layout.addWidget(self.git_name_input)
        layout.addWidget(self.git_email_input)
        layout.addLayout(row)

        return group

    def _build_git_basic_group(self):
        group = QGroupBox("三、初始化与推送")
        layout = QVBoxLayout(group)

        self.remote_url_input = QLineEdit()
        self.remote_url_input.setPlaceholderText("远程仓库 SSH 地址，例如 git@github.com:guoxiao8059-byte/RaspberryPi_Console.git")

        row1 = QHBoxLayout()
        self.git_init_btn = QPushButton("初始化 Git 仓库")
        self.git_init_btn.clicked.connect(self.git_init)

        self.git_add_commit_btn = QPushButton("添加并提交")
        self.git_add_commit_btn.clicked.connect(self.git_add_commit)

        self.git_push_btn = QPushButton("推送到 GitHub")
        self.git_push_btn.clicked.connect(self.git_push)

        row1.addWidget(self.git_init_btn)
        row1.addWidget(self.git_add_commit_btn)
        row1.addWidget(self.git_push_btn)

        layout.addWidget(self.remote_url_input)
        layout.addLayout(row1)

        return group

    def _build_git_advanced_group(self):
        group = QGroupBox("四、高级操作")
        layout = QVBoxLayout(group)

        row1 = QHBoxLayout()
        self.git_status_btn = QPushButton("查看状态")
        self.git_status_btn.clicked.connect(self.git_status)

        self.git_remote_btn = QPushButton("查看远程仓库")
        self.git_remote_btn.clicked.connect(self.git_remote_v)

        self.remove_origin_btn = QPushButton("移除 origin")
        self.remove_origin_btn.clicked.connect(self.remove_origin)

        row1.addWidget(self.git_status_btn)
        row1.addWidget(self.git_remote_btn)
        row1.addWidget(self.remove_origin_btn)

        row2 = QHBoxLayout()
        self.reset_origin_btn = QPushButton("重新设置 origin")
        self.reset_origin_btn.clicked.connect(self.reset_origin)

        self.clean_cache_btn = QPushButton("清理缓存并重新 add")
        self.clean_cache_btn.clicked.connect(self.clean_git_cache)

        self.delete_git_btn = QPushButton("删除本地 .git 仓库")
        self.delete_git_btn.clicked.connect(self.delete_local_git)

        row2.addWidget(self.reset_origin_btn)
        row2.addWidget(self.clean_cache_btn)
        row2.addWidget(self.delete_git_btn)

        layout.addWidget(QLabel("高级操作有风险，删除 .git 后，本地提交历史和远程关联会被清空。"))
        layout.addLayout(row1)
        layout.addLayout(row2)

        return group

    def choose_repo(self):
        path = QFileDialog.getExistingDirectory(self, "选择项目目录", os.getcwd())
        if path:
            self.repo_path_input.setText(path)

    def get_repo_path(self):
        path = self.repo_path_input.text().strip()
        if not path or not os.path.isdir(path):
            QMessageBox.warning(self, "路径错误", "请先选择有效的项目目录。")
            return ""
        return path

    def get_key_path(self):
        key_name = self.key_name_input.text().strip() or "id_ed25519"
        ssh_dir = os.path.join(os.path.expanduser("~"), ".ssh")
        return os.path.join(ssh_dir, key_name)

    def log(self, text):
        self.log_browser.append(text)
        self.log_browser.verticalScrollBar().setValue(
            self.log_browser.verticalScrollBar().maximum()
        )

    def run_cmd(self, command, cwd=None):
        self.log(f"\n> {command}")

        try:
            process = subprocess.run(
                command,
                cwd=cwd,
                shell=True,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                encoding="utf-8",
                errors="replace",
            )

            if process.stdout.strip():
                self.log(process.stdout.strip())

            if process.stderr.strip():
                self.log("[stderr]")
                self.log(process.stderr.strip())

            self.log(f"退出码：{process.returncode}")
            return process.returncode

        except Exception as e:
            self.log(f"执行失败：{e}")
            return -1

    def generate_ssh_key(self):
        email = self.key_email_input.text().strip()
        if not email:
            QMessageBox.warning(self, "缺少邮箱", "请输入 GitHub 邮箱。")
            return

        key_path = self.get_key_path()
        ssh_dir = os.path.dirname(key_path)
        os.makedirs(ssh_dir, exist_ok=True)

        if os.path.exists(key_path):
            reply = QMessageBox.question(
                self,
                "密钥已存在",
                f"密钥已存在：\n{key_path}\n\n是否覆盖？",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if reply != QMessageBox.Yes:
                return

            try:
                os.remove(key_path)
                if os.path.exists(key_path + ".pub"):
                    os.remove(key_path + ".pub")
            except Exception as e:
                QMessageBox.critical(self, "删除失败", str(e))
                return

        command = f'ssh-keygen -t ed25519 -C "{email}" -f "{key_path}" -N ""'
        self.run_cmd(command)

        pub_path = key_path + ".pub"
        if os.path.exists(pub_path):
            self.log("\n公钥内容如下，请复制到 GitHub：")
            with open(pub_path, "r", encoding="utf-8", errors="replace") as f:
                self.log(f.read().strip())

    def show_public_key(self):
        pub_path = self.get_key_path() + ".pub"
        if not os.path.exists(pub_path):
            QMessageBox.warning(self, "未找到公钥", f"公钥不存在：\n{pub_path}")
            return

        with open(pub_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read().strip()

        QApplication.clipboard().setText(content)
        self.log("\n公钥内容已复制到剪贴板：")
        self.log(content)

    def test_github_ssh(self):
        key_path = self.get_key_path()
        if not os.path.exists(key_path):
            QMessageBox.warning(self, "未找到私钥", f"私钥不存在：\n{key_path}")
            return

        command = f'ssh -i "{key_path}" -T git@github.com'
        self.run_cmd(command)

    def configure_git(self):
        name = self.git_name_input.text().strip()
        email = self.git_email_input.text().strip()

        if not name or not email:
            QMessageBox.warning(self, "信息不完整", "请填写 Git 用户名和邮箱。")
            return

        self.run_cmd(f'git config --global user.name "{name}"')
        self.run_cmd(f'git config --global user.email "{email}"')

    def show_git_config(self):
        self.run_cmd("git config --global --list")

    def git_init(self):
        path = self.get_repo_path()
        if not path:
            return

        self.run_cmd("git init", cwd=path)

    def git_add_commit(self):
        path = self.get_repo_path()
        if not path:
            return

        self.run_cmd("git add .", cwd=path)
        self.run_cmd('git commit -m "update"', cwd=path)

    def git_push(self):
        path = self.get_repo_path()
        if not path:
            return

        remote_url = self.remote_url_input.text().strip()
        if not remote_url:
            QMessageBox.warning(self, "缺少远程仓库", "请输入远程仓库 SSH 地址。")
            return

        self.run_cmd("git branch -M main", cwd=path)

        code = self.run_cmd("git remote get-url origin", cwd=path)
        if code != 0:
            self.run_cmd(f"git remote add origin {remote_url}", cwd=path)

        self.run_cmd("git push -u origin main", cwd=path)

    def git_status(self):
        path = self.get_repo_path()
        if path:
            self.run_cmd("git status", cwd=path)

    def git_remote_v(self):
        path = self.get_repo_path()
        if path:
            self.run_cmd("git remote -v", cwd=path)

    def remove_origin(self):
        path = self.get_repo_path()
        if not path:
            return

        reply = QMessageBox.question(
            self,
            "确认移除 origin",
            "确认移除当前本地仓库的 origin 远程地址吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        self.run_cmd("git remote remove origin", cwd=path)

    def reset_origin(self):
        path = self.get_repo_path()
        if not path:
            return

        remote_url = self.remote_url_input.text().strip()
        if not remote_url:
            QMessageBox.warning(self, "缺少远程仓库", "请输入新的远程仓库 SSH 地址。")
            return

        self.run_cmd("git remote remove origin", cwd=path)
        self.run_cmd(f"git remote add origin {remote_url}", cwd=path)
        self.run_cmd("git remote -v", cwd=path)

    def clean_git_cache(self):
        path = self.get_repo_path()
        if not path:
            return

        reply = QMessageBox.question(
            self,
            "确认清理缓存",
            "该操作会执行 git rm -r --cached .，用于重新应用 .gitignore。\n\n确认继续？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        self.run_cmd("git rm -r --cached .", cwd=path)
        self.run_cmd("git add .", cwd=path)
        self.run_cmd('git commit -m "refresh git ignore"', cwd=path)

    def delete_local_git(self):
        path = self.get_repo_path()
        if not path:
            return

        git_dir = os.path.join(path, ".git")
        if not os.path.isdir(git_dir):
            QMessageBox.information(self, "无需删除", "当前目录下没有 .git 文件夹。")
            return

        reply = QMessageBox.question(
            self,
            "危险操作确认",
            f"确认删除本地 Git 仓库吗？\n\n将删除：\n{git_dir}\n\n"
            "删除后，本地提交历史、分支、远程关联都会被清空，但项目文件不会删除。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply != QMessageBox.Yes:
            return

        reply2 = QMessageBox.question(
            self,
            "二次确认",
            "请再次确认：是否彻底删除本地 .git 文件夹？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply2 != QMessageBox.Yes:
            return

        try:
            shutil.rmtree(git_dir)
            self.log(f"\n已删除本地 Git 仓库：{git_dir}")
            self.log("项目文件仍然保留。如需重新上传，请依次执行：初始化 Git 仓库 → 添加并提交 → 推送到 GitHub。")
        except Exception as e:
            QMessageBox.critical(self, "删除失败", str(e))


def main():
    app = QApplication(sys.argv)
    window = GitTutorialApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()