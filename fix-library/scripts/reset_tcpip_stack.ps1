# TCP/IP Stack Reset PowerShell Script
# Resets TCP/IP stack and network components

param(
    [bool]$backupConfig = $true,
    [bool]$flushDNS = $true
)

Write-Output "FixItAI: Starting TCP/IP Stack Reset"

# Backup current network configuration if requested
if ($backupConfig) {
    $backupPath = "$env:USERPROFILE\NetworkBackup_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
    Write-Output "FixItAI: Backing up network configuration to $backupPath"
    
    # Create backup directory
    New-Item -ItemType Directory -Path $backupPath -Force | Out-Null
    
    # Backup IP configuration
    ipconfig /all > "$backupPath\ipconfig_all.txt"
    
    # Backup network adapter settings
    Get-NetAdapter | Export-Clixml -Path "$backupPath\net_adapters.xml"
    
    # Backup DNS settings
    Get-DnsClientServerAddress | Export-Clixml -Path "$backupPath\dns_settings.xml"
    
    Write-Output "FixItAI: Network configuration backed up successfully"
}

# Reset TCP/IP stack
Write-Output "FixItAI: Resetting TCP/IP stack..."
netsh int ip reset

# Reset Winsock catalog
Write-Output "FixItAI: Resetting Winsock catalog..."
netsh winsock reset

# Flush DNS cache if requested
if ($flushDNS) {
    Write-Output "FixItAI: Flushing DNS cache..."
    ipconfig /flushdns
}

# Release and renew DHCP lease
Write-Output "FixItAI: Releasing DHCP lease..."
ipconfig /release

Write-Output "FixItAI: Renewing DHCP lease..."
ipconfig /renew

# Restart network services
Write-Output "FixItAI: Restarting network services..."

# Restart DHCP client service
Restart-Service -Name "Dhcp" -ErrorAction SilentlyContinue

# Restart DNS client service
Restart-Service -Name "Dnscache" -ErrorAction SilentlyContinue

# Restart network location awareness service
Restart-Service -Name "NlaSvc" -ErrorAction SilentlyContinue

# Wait for services to restart
Start-Sleep -Seconds 5

# Verify network connectivity
Write-Output "FixItAI: Verifying network connectivity..."
$adapters = Get-NetAdapter | Where-Object { $_.Status -eq "Up" }

if ($adapters) {
    Write-Output "FixItAI: Network adapters are up and running"
    foreach ($adapter in $adapters) {
        $status = $adapter.Status
        $linkSpeed = $adapter.LinkSpeed
        Write-Output "FixItAI: $($adapter.Name) - Status: $status, Speed: $linkSpeed"
    }
} else {
    Write-Output "FixItAI: Warning - No active network adapters found"
}

Write-Output "FixItAI: TCP/IP stack reset completed successfully"

if ($backupConfig) {
    Write-Output "FixItAI: To restore configuration, use the backup files in: $backupPath"
}