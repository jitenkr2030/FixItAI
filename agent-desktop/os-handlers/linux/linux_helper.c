#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/sysinfo.h>

void reset_network() {
    printf("FixItAI: Resetting network stack (Linux native)\n");
    
    // Execute network reset commands
    const char* commands[] = {
        "systemctl restart NetworkManager",
        "systemd-resolve --flush-caches",
        "ip link set lo down",
        "ip link set lo up"
    };
    
    int num_commands = sizeof(commands) / sizeof(commands[0]);
    
    for (int i = 0; i < num_commands; i++) {
        printf("FixItAI: Executing: %s\n", commands[i]);
        
        int result = system(commands[i]);
        if (result == 0) {
            printf("FixItAI: Command executed successfully\n");
        } else {
            printf("FixItAI: Command failed with code: %d\n", result);
        }
        
        sleep(1);
    }
    
    printf("FixItAI: Network reset completed\n");
}

void get_system_info() {
    printf("FixItAI: Getting system information (Linux native)\n");
    
    // Get system information using sysinfo
    struct sysinfo info;
    if (sysinfo(&info) == 0) {
        printf("FixItAI: System uptime: %ld seconds\n", info.uptime);
        printf("FixItAI: Total RAM: %ld MB\n", info.totalram / (1024 * 1024));
        printf("FixItAI: Free RAM: %ld MB\n", info.freeram / (1024 * 1024));
        printf("FixItAI: Process count: %d\n", info.procs);
    }
    
    // Execute additional system info commands
    const char* commands[] = {
        "uname -a",
        "lscpu",
        "df -h"
    };
    
    int num_commands = sizeof(commands) / sizeof(commands[0]);
    
    for (int i = 0; i < num_commands; i++) {
        printf("FixItAI: Executing: %s\n", commands[i]);
        
        FILE* pipe = popen(commands[i], "r");
        if (pipe) {
            char buffer[128];
            while (fgets(buffer, sizeof(buffer), pipe) != NULL) {
                printf("FixItAI: %s", buffer);
            }
            pclose(pipe);
        } else {
            printf("FixItAI: Failed to execute command\n");
        }
    }
    
    printf("FixItAI: System information retrieval completed\n");
}

void check_permissions() {
    printf("FixItAI: Checking system permissions (Linux native)\n");
    
    // Check if we have necessary permissions
    const char* files_to_check[] = {
        "/etc/passwd",
        "/var/log/syslog",
        "/proc/cpuinfo"
    };
    
    int num_files = sizeof(files_to_check) / sizeof(files_to_check[0]);
    
    for (int i = 0; i < num_files; i++) {
        printf("FixItAI: Checking access to: %s\n", files_to_check[i]);
        
        if (access(files_to_check[i], R_OK) == 0) {
            printf("FixItAI: Read access granted\n");
        } else {
            printf("FixItAI: Read access denied\n");
        }
    }
    
    printf("FixItAI: Permission check completed\n");
}

int main(int argc, char* argv[]) {
    printf("FixItAI: Linux Native Helper Started\n");
    
    if (argc < 2) {
        printf("Usage: linux_helper <command>\n");
        return 1;
    }
    
    char* command = argv[1];
    
    if (strcmp(command, "network_reset") == 0) {
        reset_network();
    } else if (strcmp(command, "system_info") == 0) {
        get_system_info();
    } else if (strcmp(command, "permission_check") == 0) {
        check_permissions();
    } else {
        printf("Unknown command: %s\n", command);
        return 1;
    }
    
    return 0;
}