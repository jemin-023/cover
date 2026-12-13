# kg.ps1 - run the Kaggle CLI as one of the project's accounts. Usage: tools\kg.ps1 <account> <kaggle args...>
#   accounts: alibabawan | pandeyysurabhi | iiitpune   (credential files live in %USERPROFILE%\.kaggle\accounts\<account>.json,
#   outside the repo; never copy keys into the repo or into logs)
# Uses $args (not a param block) so that kaggle flags such as -p are not captured by PowerShell common parameters.
$Account = $args[0]
$KArgs = @($args | Select-Object -Skip 1)
$f = Join-Path $env:USERPROFILE ".kaggle\accounts\$Account.json"
if (-not (Test-Path $f)) { Write-Error "no credential file for account '$Account'"; exit 2 }
$j = Get-Content $f -Raw | ConvertFrom-Json
$env:KAGGLE_USERNAME = $j.username
$env:KAGGLE_KEY = $j.key
$env:PYTHONIOENCODING = "utf-8"
$exe = Join-Path $env:APPDATA "Python\Python314\Scripts\kaggle.exe"
& $exe @KArgs
exit $LASTEXITCODE
