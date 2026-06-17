@echo off
REM 亚马逊 SP 广告分析 - 便捷运行脚本
cd /d "%USERPROFILE%\amazon-sp-ads-analysis"
uv run python run_analysis.py %*
echo.
echo 按任意键退出...
pause >nul
