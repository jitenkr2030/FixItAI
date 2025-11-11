#!/bin/bash

# System File Repair Script
# Scans and repairs corrupted system files

set -e

BACKUP_DIR="/tmp/system_backup_$(date +%Y%m%d_%H%M%S)"
PACKAGE_MANAGER="auto"
FORCE_REINSTALL=false

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --package-manager)
            PACKAGE_MANAGER="$2"
            shift 2
            ;;
        --force-reinstall)
            FORCE_REINSTALL=true
            shift
            ;;
        --help)
            echo "Usage: $0 [--package-manager auto|apt|yum|dnf] [--force-reinstall]"
            echo "  --package-manager: Specify package manager (default: auto)"
            echo "  --force-reinstall: Force reinstallation of broken packages"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

echo "FixItAI: Starting System File Repair"
echo "FixItAI: Backup directory: $BACKUP_DIR"

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Detect package manager
if [[ "$PACKAGE_MANAGER" == "auto" ]]; then
    if command -v apt >/dev/null 2>&1; then
        PACKAGE_MANAGER="apt"
    elif command -v yum >/dev/null 2>&1; then
        PACKAGE_MANAGER="yum"
    elif command -v dnf >/dev/null 2>&1; then
        PACKAGE_MANAGER="dnf"
    else
        echo "FixItAI: Error: No supported package manager found"
        exit 1
    fi
fi

echo "FixItAI: Using package manager: $PACKAGE_MANAGER"

# Backup package list
echo "FixItAI: Backing up package list..."
case "$PACKAGE_MANAGER" in
    apt)
        dpkg --get-selections > "$BACKUP_DIR/package_list.txt"
        ;;
    yum|dnf)
        rpm -qa > "$BACKUP_DIR/package_list.txt"
        ;;
esac

# Check system integrity
echo "FixItAI: Checking system integrity..."

# Check for broken packages
case "$PACKAGE_MANAGER" in
    apt)
        echo "FixItAI: Checking for broken packages..."
        if ! apt-get check >/dev/null 2>&1; then
            echo "FixItAI: Broken packages detected, attempting to fix..."
            apt-get -f install -y
            dpkg --configure -a
        fi
        ;;
    yum)
        echo "FixItAI: Checking for broken packages..."
        if yum check-updates >/dev/null 2>&1; then
            echo "FixItAI: System appears to be intact"
        else
            echo "FixItAI: Issues detected, attempting to fix..."
            yum clean all
            yum update -y
        fi
        ;;
    dnf)
        echo "FixItAI: Checking for broken packages..."
        if ! dnf check >/dev/null 2>&1; then
            echo "FixItAI: Issues detected, attempting to fix..."
            dnf clean all
            dnf update -y
        fi
        ;;
esac

# Repair broken packages
if [[ "$FORCE_REINSTALL" == "true" ]]; then
    echo "FixItAI: Force reinstalling broken packages..."
    case "$PACKAGE_MANAGER" in
        apt)
            # Get list of broken packages
            broken_packages=$(dpkg -l | grep -E "^rc" | awk '{print $2}')
            if [[ -n "$broken_packages" ]]; then
                echo "$broken_packages" | xargs -r apt-get install -y --reinstall
            fi
            ;;
        yum|dnf)
            # Reinstall all packages (this is aggressive)
            echo "FixItAI: Reinstalling all packages (this may take a while)..."
            if [[ "$PACKAGE_MANAGER" == "yum" ]]; then
                yum reinstall -y $(yum list installed | awk 'NR>1 {print $1}')
            else
                dnf reinstall -y $(dnf list installed | awk 'NR>1 {print $1}')
            fi
            ;;
    esac
fi

# Check filesystem integrity
echo "FixItAI: Checking filesystem integrity..."
if command -v fsck >/dev/null 2>&1; then
    # Note: fsck requires root and should be run on unmounted filesystems
    echo "FixItAI: Filesystem check would require system reboot. Skipping for safety."
fi

# Check disk space
echo "FixItAI: Checking disk space..."
df -h | grep -E "Filesystem|/dev/"

# Check system logs for errors
echo "FixItAI: Checking system logs for errors..."
if command -v journalctl >/dev/null 2>&1; then
    # Check recent errors
    journalctl --since "1 hour ago" --priority=err --no-pager | tail -n 10
else
    # Check syslog
    tail -n 10 /var/log/syslog 2>/dev/null || tail -n 10 /var/log/messages 2>/dev/null
fi

# Verify critical system files
echo "FixItAI: Verifying critical system files..."
critical_files=(
    "/etc/passwd"
    "/etc/group"
    "/etc/shadow"
    "/etc/fstab"
    "/etc/hosts"
    "/etc/resolv.conf"
)

for file in "${critical_files[@]}"; do
    if [[ -f "$file" ]]; then
        if [[ -r "$file" ]]; then
            echo "FixItAI: $file - OK"
        else
            echo "FixItAI: $file - Permission denied"
        fi
    else
        echo "FixItAI: $file - Not found"
    fi
done

# Generate system report
echo "FixItAI: Generating system report..."
{
    echo "=== FixItAI System Repair Report ==="
    echo "Date: $(date)"
    echo "Package Manager: $PACKAGE_MANAGER"
    echo "Force Reinstall: $FORCE_REINSTALL"
    echo ""
    echo "=== System Information ==="
    uname -a
    echo ""
    echo "=== Disk Usage ==="
    df -h
    echo ""
    echo "=== Memory Usage ==="
    free -h
    echo ""
    echo "=== Package Status ==="
    case "$PACKAGE_MANAGER" in
        apt)
            apt-get --just-print upgrade 2>/dev/null | grep -E "^Inst " | wc -l
            ;;
        yum|dnf)
            if [[ "$PACKAGE_MANAGER" == "yum" ]]; then
                yum check-update | wc -l
            else
                dnf check-update | wc -l
            fi
            ;;
    esac
} > "$BACKUP_DIR/system_report.txt"

echo "FixItAI: System file repair completed"
echo "FixItAI: Backup and report files stored in: $BACKUP_DIR"
echo "FixItAI: System report generated: $BACKUP_DIR/system_report.txt"