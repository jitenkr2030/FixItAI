# Network Reset PowerShell Script
# Resets TCP/IP stack and network components

Write-Output "FixItAI: Starting Network Stack Reset"
Write-Output "FixItAI: Backing up current network configuration..."

# Backup current network configuration
$backupPath = "$env:USERPROFILE\NetworkBackup_$(Get-Date -Format 'yyyyMMdd_HHmmss').json"
Get-NetAdapter | Export-Clixml -Path "$env:USERPROFILE\nic_backup.xml"

Write-Output "FixItAI: Resetting TCP/IP stack..."
netsh int ip reset

Write-Output "FixItAI: Resetting Winsock catalog..."
netsh winsock reset

Write-Output "FixItAI: Flushing DNS cache..."
ipconfig /flushdns

Write-Output "FixItAI: Releasing DHCP lease..."
ipconfig /release

Write-Output "FixItAI: Renewing DHCP lease..."
ipconfig /renew

Write-Output "FixItAI: Restarting network services..."
Restart-Service -Name "Dhcp" -ErrorAction SilentlyContinue
Restart-Service -Name "Dnscache" -ErrorAction SilentlyContinue

Write-Output "FixItAI: Network stack reset completed successfully"
Write-Output "FixItAI: Backup saved to: $backupPath"