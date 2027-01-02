# Prints the environment for a new Herdr pane as NAME=value lines, read by shell.cmd.
# The folder's own .claude\settings.local.json wins, then its parents' (worktrees live inside the project).
$d = (Get-Location).Path
while($d){
  $f = Join-Path $d '.claude\settings.local.json'
  if(Test-Path $f){ $p = (Get-Content -Raw $f | ConvertFrom-Json).env.CONDA_PREFIX; if($p){ "E=$p"; break } }
  $d = Split-Path $d
}
# the console Herdr was started from must not lend its environment to a folder that names none
"PATH=$env:USERPROFILE\.herdr;" + (($env:PATH -split ';' | Where-Object { $_ -and $_ -ne "$env:USERPROFILE\.herdr" -and $_ -notmatch '\\anaconda3(\\(envs\\|Library|Scripts|bin)|\\?$)' }) -join ';')
