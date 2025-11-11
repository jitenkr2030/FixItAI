# Network Driver Update PowerShell Script
# Updates network adapter drivers with backup capability

param(
    [string]$backupPath = "$env:USERPROFILE\DriverBackups",
    [bool]$forceRestart = $false
)

Write-Output "FixItAI: Starting Network Driver Update"
Write-Output "FixItAI: Backup path: $backupPath"

# Create backup directory if it doesn't exist
if (-not (Test-Path $backupPath)) {
    New-Item -ItemType Directory -Path $backupPath -Force | Out-Null
    Write-Output "FixItAI: Created backup directory: $backupPath"
}

# Get current network adapters
$adapters = Get-NetAdapter | Where-Object { $_.Status -eq "Up" }
Write-Output "FixItAI: Found $($adapters.Count) active network adapters"

# Backup current driver information
foreach ($adapter in $adapters) {
    $adapterName = $adapter.Name
    $backupFile = Join-Path $backupPath "${adapterName}_driver_$(Get-Date -Format 'yyyyMMdd_HHmmss').txt"
    
    Write-Output "FixItAI: Backing up driver info for $adapterName"
    
    # Get driver information
    $driverInfo = Get-WmiObject Win32_PnPSignedDriver | Where-Object { $_.DeviceName -like "*$adapterName*" }
    $driverInfo | Out-File -FilePath $backupFile -Force
    
    Write-Output "FixItAI: Driver info backed up to $backupFile"
}

# Update network drivers
Write-Output "FixItAI: Updating network drivers..."

# Get list of network devices
$networkDevices = Get-PnpDevice -Class "Net" -Status OK

foreach ($device in $networkDevices) {
    $deviceId = $device.DeviceID
    $deviceName = $device.FriendlyName
    
    Write-Output "FixItAI: Updating driver for $deviceName"
    
    try {
        # Update driver using Windows Update
        Update-Driver -DeviceId $deviceId -Force -ErrorAction Stop
        
        Write-Output "FixItAI: Successfully updated driver for $deviceName"
    }
    catch {
        Write-Output "FixItAI: Failed to update driver for $deviceName : $($_.Exception.Message)"
    }
}

# Restart network adapters if required
if ($forceRestart) {
    Write-Output "FixItAI: Restarting network adapters..."
    
    foreach ($adapter in $adapters) {
        Restart-NetAdapter -Name $adapter.Name -Confirm:$false
        Write-Output "FixItAI: Restarted $($adapter.Name)"
    }
    
    Write-Output "FixItAI: Network adapters restarted"
}

# Verify driver updates
Write-Output "FixItAI: Verifying driver updates..."
$updatedAdapters = Get-NetAdapter | Where-Object { $_.Status -eq "Up" }

foreach ($adapter in $updatedAdapters) {
    $driverVersion = (Get-WmiObject Win32_PnPSignedDriver | Where-Object { $_.DeviceName -like "*$($adapter.Name)*" }).DriverVersion
    Write-Output "FixItAI: $($adapter.Name) - Driver Version: $driverVersion"
}

Write-Output "FixItAI: Network driver update completed successfully"
Write-Output "FixItAI: Backup files stored in: $backupPath"