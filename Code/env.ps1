# Session settings for this project (nothing is changed permanently).
# Use from the repository root:  . .\Code\env.ps1
# Your own paths (model cache, virtual environment) go in Code\env.local.ps1, which is not committed.

$env:HF_HUB_DISABLE_SYMLINKS_WARNING = "1"    # Windows without developer mode cannot make symlinks
$env:PYTHONUTF8 = "1"                         # read and write UTF-8 everywhere
$env:USE_HUB_KERNELS = "NO"                   # transformers must not download and run code from the Hub

if (Test-Path "$PSScriptRoot\env.local.ps1") { . "$PSScriptRoot\env.local.ps1" }
