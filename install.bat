@echo off
REM Session 压缩技能 - Windows 安装脚本

echo ============================================================
echo Session 压缩技能安装程序
echo ============================================================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)

echo [OK] Python 已安装

REM 获取 CoPaw 目录
set COPAW_HOME=%USERPROFILE%\.copaw
if not exist "%COPAW_HOME%" (
    echo [错误] 未找到 CoPaw 目录：%COPAW_HOME%
    pause
    exit /b 1
)

echo [OK] CoPaw 目录：%COPAW_HOME%

REM 创建 skill 目录
set SKILL_DIR=%COPAW_HOME%\active_skills\session-compress
if not exist "%SKILL_DIR%" (
    echo [信息] 创建 skill 目录...
    mkdir "%SKILL_DIR%"
)

REM 复制文件
echo [信息] 复制技能文件...
copy /Y "compress_session.py" "%SKILL_DIR%\" >nul
copy /Y "SKILL.md" "%SKILL_DIR%\" >nul
copy /Y "README.md" "%SKILL_DIR%\" >nul

if not exist "%SKILL_DIR%\examples" mkdir "%SKILL_DIR%\examples"
if exist "examples\*.*" copy /Y "examples\*.*" "%SKILL_DIR%\examples\" >nul

if not exist "%SKILL_DIR%\tests" mkdir "%SKILL_DIR%\tests"
if exist "tests\*.*" copy /Y "tests\*.*" "%SKILL_DIR%\tests\" >nul

echo [OK] 文件复制完成

REM 验证安装
echo [信息] 验证安装...
if exist "%SKILL_DIR%\compress_session.py" (
    echo [OK] 压缩脚本已安装
) else (
    echo [错误] 压缩脚本安装失败
    pause
    exit /b 1
)

if exist "%SKILL_DIR%\SKILL.md" (
    echo [OK] 技能文档已安装
) else (
    echo [错误] 技能文档安装失败
    pause
    exit /b 1
)

echo.
echo ============================================================
echo 安装完成！
echo ============================================================
echo.
echo 技能位置：%SKILL_DIR%
echo.
echo 下一步:
echo 1. 重启 CoPaw
echo 2. 配置 HEARTBEAT.md（参考 examples\heartbeat_config.md）
echo 3. 配置 AGENTS.md（参考 examples\agents_config.md）
echo 4. 测试：python %SKILL_DIR%\compress_session.py --check
echo.
echo 详细使用说明请查看：README.md
echo ============================================================
echo.
pause
