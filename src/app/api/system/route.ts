import { NextRequest, NextResponse } from 'next/server';

export async function GET() {
  try {
    // In a real implementation, this would gather actual system information
    // For demo purposes, we'll return mock system data
    const systemInfo = {
      os: {
        name: 'Windows 11 Pro',
        version: '22H2',
        build: '22621.3155',
        architecture: '64-bit'
      },
      hardware: {
        cpu: 'Intel(R) Core(TM) i7-10700K CPU @ 3.80GHz',
        ram: '16 GB',
        storage: '512 GB SSD',
        gpu: 'NVIDIA GeForce RTX 3070'
      },
      network: {
        adapter: 'Intel(R) Wi-Fi 6 AX200 160MHz',
        ip: '192.168.1.100',
        dns: '8.8.8.8, 8.8.4.4',
        status: 'Connected'
      },
      software: {
        antivirus: 'Windows Defender',
        firewall: 'Windows Firewall',
        lastUpdate: '2024-01-15T10:30:00Z'
      },
      performance: {
        cpuUsage: 45,
        memoryUsage: 68,
        diskUsage: 72,
        networkLatency: 12
      },
      issues: [
        {
          id: 'issue-001',
          type: 'network',
          severity: 'medium',
          description: 'High network latency detected',
          timestamp: '2024-01-15T14:30:00Z'
        },
        {
          id: 'issue-002',
          type: 'performance',
          severity: 'low',
          description: 'High memory usage by background processes',
          timestamp: '2024-01-15T14:25:00Z'
        }
      ]
    };

    return NextResponse.json({
      success: true,
      systemInfo,
      timestamp: new Date().toISOString()
    });

  } catch (error) {
    console.error('System info API error:', error);
    return NextResponse.json(
      { 
        error: 'Failed to retrieve system information',
        details: error instanceof Error ? error.message : 'Unknown error'
      },
      { status: 500 }
    );
  }
}