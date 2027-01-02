@echo off
rem Herdr pane shell: turns on the conda environment of the project folder (env.CONDA_PREFIX in
rem .claude\settings.local.json), the same one Claude itself takes from there. Herdr restores panes
rem from its own server, so an environment typed by hand would not come back.
for %%V in (E CONDA_PREFIX CONDA_DEFAULT_ENV CONDA_SHLVL CONDA_PROMPT_MODIFIER) do set "%%V="
set "PROMPT=$P$G"
for /f "tokens=1* delims==" %%A in ('powershell -NoProfile -ExecutionPolicy Bypass -File "%USERPROFILE%\.herdr\env.ps1" ^<nul') do set "%%A=%%B"
if defined E call "%USERPROFILE%\anaconda3\Scripts\activate.bat" "%E%"
set "E="
cmd.exe /k
