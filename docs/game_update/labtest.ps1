param([string]$name)
$ErrorActionPreference='Stop'
$u="$HOME\mt-work\upd1228";$b="D:\mt-lab\MotorTown\Binaries\Win64";$g="D:\mt-lab\MotorTown\Content\Paks"
$dir="$u\$name";$cfg="$dir\Saved\Config\Windows";New-Item -ItemType Directory $cfg | Out-Null
$ini=(Get-Content "$env:LOCALAPPDATA\MotorTown\Saved\Config\Windows\CustomPak.ini" -Raw).Replace('d:/steamlibrary/steamapps/common/motor town/','d:/mt-lab/')
foreach($n in (Get-ChildItem $g -Name '*.pak')){
 $ix=[regex]::Match($ini,"Pak(\d+)\.StableKey=[^\r\n]+/"+[regex]::Escape($n.ToLower())).Groups[1].Value
 if($ix){$ini=$ini -replace "Pak$ix\.LastSeenFingerprint=\d+",("Pak$ix.LastSeenFingerprint="+(Get-Item "$g\$n").Length)}elseif($n -ne 'MotorTown-Windows.pak'){"no ini key $n"}
}
[IO.File]::WriteAllText("$cfg\CustomPak.ini",$ini)
$log="$b\ue4ss\UE4SS.log";if(Test-Path $log){Remove-Item $log}
$p=Start-Process "$b\MotorTown-Win64-Shipping.exe" -WorkingDirectory $b -ArgumentList "-nosteam -nullrhi -nosound -unattended -NoSplash -UserDir=$dir" -WindowStyle Hidden -PassThru
$done=$false
for($i=0;$i -lt 21;$i++){ if($p.WaitForExit(5000)){$done=$true;break}; if((Test-Path $log) -and (Select-String -Path $log -Pattern 'REGCHECK done')){break} }
if(!$done){Start-Sleep 5; $p.Kill();$p.WaitForExit()}
Copy-Item $log "$dir\boot.log" -ErrorAction SilentlyContinue
$err=Get-ChildItem "$dir\Saved\Crashes\*\CrashContext.runtime-xml" -ErrorAction SilentlyContinue | ForEach-Object {([xml](Get-Content $_.FullName -Raw)).FGenericCrashContext.RuntimeProperties.ErrorMessage}
"$name paks=$((Get-ChildItem "$g\*.pak").Count) exited=$done enabled=$((Select-String -Path "$cfg\CustomPak.ini" -Pattern 'UserEnabled=True').Count) seconds=$($i*5) crash=$err"
