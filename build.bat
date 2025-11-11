@echo off
chcp 65001 >nul
echo ========================================
echo 🚀 SSH 部署工具 - 一键打包
echo ========================================
echo.

python build.py

echo.
echo 按任意键退出...
pause >nul

