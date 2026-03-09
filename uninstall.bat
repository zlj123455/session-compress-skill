@echo off
REM Session 压缩技能 - Windows 卸载脚本

echo ============================================================
echo Session 压缩技能卸载程序
echo ============================================================
echo.

set COPAW_HOME=%USERPROFILE%\.copaw
set SKILL_DIR=%COPAW_HOME%\active_skills\session-compress

if not exist "%SKILL_DIR%" (
    echo [信息] 技能未安装：%SKILL_DIR%
    pause
    exit /b 0
)

echo [信息] 找到已安装的技能：%SKILL_DIR%
echo.
set /p confirm="确定要卸载吗？(Y/N): "
if /i not "%confirm%"=="Y" (
    echo [取消] 卸载已取消
    pause
    exit /b 0
)

echo [信息] 删除技能目录...
rmdir /s /q "%SKILL_DIR%"

if exist "%SKILL_DIR%" (
    echo [错误] 删除失败
    pause
    exit /b 1
)

echo.
echo ============================================================
echo 卸载完成！
echo ============================================================
echo.
echo 注意：session 文件和备份文件已保留，不会被删除
echo 如需恢复技能，重新运行 install.bat
echo.
pause
