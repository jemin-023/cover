# One-line wrapper: all logic is in demo_driver.py. On stage call py code\fl\docker\demo_driver.py directly.
py "$PSScriptRoot\demo_driver.py" @args
exit $LASTEXITCODE
