# PowerShell script to create desktop shortcut for Santhali Translator
# Run this once to create a desktop shortcut

$WScriptShell = New-Object -ComObject WScript.Shell
$Desktop = [System.Environment]::GetFolderPath('Desktop')
$ShortcutPath = "$Desktop\Santhali Translator.lnk"
$TargetPath = "$PSScriptRoot\start.bat"
$IconPath = "$PSScriptRoot\start.bat"

$Shortcut = $WScriptShell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = $TargetPath
$Shortcut.WorkingDirectory = $PSScriptRoot
$Shortcut.Description = "Start Santhali Translator - Language Translation Tool"
$Shortcut.IconLocation = "%SystemRoot%\System32\SHELL32.dll,14"
$Shortcut.Save()

Write-Host "✓ Desktop shortcut created successfully!" -ForegroundColor Green
Write-Host "Location: $ShortcutPath" -ForegroundColor Cyan
Write-Host ""
Write-Host "You can now double-click 'Santhali Translator' on your desktop to start the application." -ForegroundColor Yellow
pause
