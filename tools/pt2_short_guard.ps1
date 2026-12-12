# runs the two Part 2 Short renders one after another, each only when no other render is running
function Busy { Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^(python|ffmpeg)' -and $_.CommandLine -match 'run\.py render|pt2_|pt_short_render|pt1_build' -and $_.CommandLine -notmatch 'pt2_short_guard' } }
Set-Location C:\Users\Radhika\Mana_Vizhippunarvu
foreach ($s in 1,2) {
  while (Busy) { Start-Sleep 30 }
  Start-Sleep 5
  if (Busy) { while (Busy) { Start-Sleep 30 } }
  Write-Output "start short $s $(Get-Date)"
  & .\.venv\Scripts\python.exe tools\pt2_short_render.py $s
  Write-Output "end short $s $(Get-Date) rc=$LASTEXITCODE"
}
