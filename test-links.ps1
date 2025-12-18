# Test script: Check if all links are accessible

# List of links to check
$links = @(
    "https://mirrors.aliyun.com/pypi/simple/",
    "https://registry.npmmirror.com/",
    "https://mirrors.huaweicloud.com/python/3.10.11/python-3.10.11-amd64.exe",
    "https://npmmirror.com/mirrors/node/v20.10.0/node-v20.10.0-x64.msi"
)

# Run all tests with optimized settings
Write-Host "Testing all links..."
Write-Host "=" * 60

$allSuccess = $true
foreach ($link in $links) {
    Write-Host "Testing $link..."
    try {
        # Use HEAD method with minimal timeout to check only connectivity
        $response = Invoke-WebRequest -Uri $link -Method HEAD -UseBasicParsing -TimeoutSec 2 -MaximumRedirection 1
        Write-Host "OK: $link is accessible" -ForegroundColor Green
    } catch {
        Write-Host "ERROR: $link is not accessible" -ForegroundColor Red
        $allSuccess = $false
    }
    Write-Host "-" * 60
}

# Output results
if ($allSuccess) {
    Write-Host "All links are accessible!" -ForegroundColor Green
} else {
    Write-Host "Some links are not accessible!" -ForegroundColor Red
}
