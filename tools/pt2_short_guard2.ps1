function Busy { Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^(python|ffmpeg)' -and $_.CommandLine -match 'run\.py render|pt2_|pt_short_render|pt1_build' -and $_.CommandLine -notmatch 'pt2_short_guard' } }
Set-Location C:\Users\Radhika\Mana_Vizhippunarvu
foreach ($j in @(@('2',''),@('1','--nosfx'),@('2','--nosfx'))) {
  while (Busy) { Start-Sleep 30 }
  Write-Output "start $j $(Get-Date)"
  if ($j[1]) { & .\.venv\Scripts\python.exe tools\pt2_short_render.py $j[0] $j[1] } else { & .\.venv\Scripts\python.exe tools\pt2_short_render.py $j[0] }
  Write-Output "end $j rc=$LASTEXITCODE"
}
Write-Output ALLDONE
