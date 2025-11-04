@echo off
chcp 65001 >nul
title MedSafe 前端启动

echo ============================================================
echo          MedSafe - 药物相互作用智能检查器
echo                     前端启动脚本
echo ============================================================
echo.

echo [1/3] 检查Node.js环境...
where node >nul 2>&1
if %errorlevel% neq 0 (
    echo ✗ 未找到Node.js
    echo.
    echo 请先安装Node.js: https://nodejs.org/
    pause
    exit /b 1
)

node -v
npm -v
echo ✓ Node.js环境正常
echo.

echo [2/3] 检查依赖包...
if not exist node_modules (
    echo 首次运行，正在安装依赖包...
    echo 这可能需要几分钟时间，请耐心等待...
    echo.
    call npm install
    if %errorlevel% neq 0 (
        echo ✗ 依赖安装失败
        pause
        exit /b 1
    )
    echo ✓ 依赖安装完成
) else (
    echo ✓ 依赖包已存在
)
echo.

echo [3/3] 启动开发服务器...
echo ============================================================
echo 前端将在浏览器自动打开
echo 地址: http://localhost:3000
echo 按 Ctrl+C 停止服务器
echo ============================================================
echo.

npm start
