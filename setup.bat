@echo off
REM 神工系统 V3.1 安装脚本
REM 创建必要的目录

echo 正在初始化神工系统...

REM 创建目录
if not exist "data" mkdir data
if not exist "data\characters" mkdir data\characters
if not exist "output" mkdir output
if not exist "logs" mkdir logs

REM 初始化数据库
python src\init_project.py

echo 安装完成！
pause
