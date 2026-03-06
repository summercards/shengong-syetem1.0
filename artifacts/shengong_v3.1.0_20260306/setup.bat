@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo ============================================
echo   神工系统 V3.1 - 安装脚本
echo ============================================
echo.

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

echo [1/4] 检查Python环境...
python --version
echo.

:: 创建虚拟环境
echo [2/4] 创建虚拟环境...
if not exist "venv" (
    python -m venv venv
    echo   虚拟环境创建成功
) else (
    echo   虚拟环境已存在
)
echo.

:: 激活虚拟环境
echo [3/4] 安装依赖...
call venv\Scripts\activate.bat
pip install -r requirements.txt --quiet
echo   依赖安装完成
echo.

:: 初始化数据库
echo [4/4] 初始化数据库...
python src\init_project.py
echo.

echo ============================================
echo   安装完成！
echo ============================================
echo.
echo 运行系统:
echo   call venv\Scripts\activate.bat
echo   python src\orchestrator\auto_run.py
echo.

pause
