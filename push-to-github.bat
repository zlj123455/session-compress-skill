@echo off
REM 一键推送到 GitHub 脚本

echo ============================================================
echo Session 压缩技能 - 推送到 GitHub
echo ============================================================
echo.

REM 检查 Git
git --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Git，请先安装 Git
    echo 下载地址：https://git-scm.com/downloads
    pause
    exit /b 1
)

echo [OK] Git 已安装
echo.

REM 获取 GitHub 用户名
set /p GITHUB_USERNAME="请输入你的 GitHub 用户名："
if "%GITHUB_USERNAME%"=="" (
    echo [错误] 用户名不能为空
    pause
    exit /b 1
)

echo.
echo [信息] 将推送到：https://github.com/%GITHUB_USERNAME%/session-compress-skill
echo.

REM 检查是否已存在远程仓库
git remote -v | findstr origin >nul
if not errorlevel 1 (
    echo [警告] 已存在远程仓库
    set /p confirm="是否删除并重新添加？(Y/N): "
    if /i "%confirm%"=="Y" (
        git remote remove origin
        echo [OK] 已删除旧远程仓库
    ) else (
        echo [取消] 操作已取消
        pause
        exit /b 0
    )
)

REM 添加远程仓库
echo [信息] 添加远程仓库...
git remote add origin https://github.com/%GITHUB_USERNAME%/session-compress-skill.git
if errorlevel 1 (
    echo [错误] 添加远程仓库失败
    pause
    exit /b 1
)
echo [OK] 远程仓库已添加

echo.
echo [信息] 推送到 GitHub...
echo.

REM 推送
git push -u origin master
if errorlevel 1 (
    echo.
    echo [错误] 推送失败！
    echo.
    echo 可能原因：
    echo 1. GitHub 仓库不存在 - 请先在 https://github.com/new 创建仓库
    echo 2. 认证失败 - 请使用 GitHub Token 或配置 SSH
    echo 3. 网络问题 - 请检查网络连接
    echo.
    echo 详细指南请查看：GITHUB_PUSH_GUIDE.md
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo 🎉 推送成功！
echo ============================================================
echo.
echo 仓库地址：https://github.com/%GITHUB_USERNAME%/session-compress-skill
echo.
echo 下一步:
echo 1. 在浏览器打开上面的链接
echo 2. 验证所有文件已上传
echo 3. 分享给其他人使用：
echo    npx skills add %GITHUB_USERNAME%/session-compress-skill -g -y
echo.
echo 详细指南请查看：GITHUB_PUSH_GUIDE.md
echo ============================================================
echo.
pause
