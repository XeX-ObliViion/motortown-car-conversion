param([string]$name)
$root="$env:USERPROFILE\mt-server\local721";$exe="$root\MotorTown\Binaries\Win64\MotorTownServer-Win64-Shipping.exe";$log="$root\MotorTown\Binaries\Win64\ue4ss\UE4SS.log"
$out="$env:USERPROFILE\mt-work\upd1228\$name";New-Item -ItemType Directory $out | Out-Null
if(Test-Path $log){Remove-Item $log}
$p=Start-Process $exe -ArgumentList "Jeju_World?listen?","-server","-log" -WorkingDirectory $root -PassThru -WindowStyle Hidden
$x=$false
for($i=0;$i -lt 30;$i++){ if($p.WaitForExit(5000)){$x=$true;break}; if((Test-Path $log) -and (Select-String -Path $log -Pattern 'REGCHECK done')){break} }
$p.Refresh(); "$name exited=$x code=$(if($x){$p.ExitCode}) seconds=$($i*5) mem=$(if(!$x){[int]($p.WorkingSet64/1MB)})MB"
if(!$x){$p.Kill();$p.WaitForExit()}
Copy-Item $log "$out\ue4ss.log" -ErrorAction SilentlyContinue
