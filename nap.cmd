@echo off
"@PYTHON@" -X utf8 "%USERPROFILE%\.herdr\nap.py" %~1
cls
claude --resume %~1
