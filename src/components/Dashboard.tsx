'use client';

import { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { 
  Activity, 
  AlertTriangle, 
  CheckCircle, 
  Cpu, 
  Database, 
  HardDrive, 
  Network, 
  RefreshCw, 
  Shield, 
  Wifi,
  Zap,
  Monitor,
  MemoryStick,
  Settings
} from 'lucide-react';

interface SystemInfo {
  os: {
    name: string;
    version: string;
    build: string;
    architecture: string;
  };
  hardware: {
    cpu: string;
    ram: string;
    storage: string;
    gpu: string;
  };
  network: {
    adapter: string;
    ip: string;
    dns: string;
    status: string;
  };
  software: {
    antivirus: string;
    firewall: string;
    lastUpdate: string;
  };
  performance: {
    cpuUsage: number;
    memoryUsage: number;
    diskUsage: number;
    networkLatency: number;
  };
  issues: Array<{
    id: string;
    type: string;
    severity: string;
    description: string;
    timestamp: string;
  }>;
}

interface Diagnosis {
  problem: string;
  rootCause: string;
  solution: string[];
  confidence: number;
  estimatedTime: string;
  category: string;
}

export default function Dashboard() {
  const [systemInfo, setSystemInfo] = useState<SystemInfo | null>(null);
  const [diagnosis, setDiagnosis] = useState<Diagnosis | null>(null);
  const [loading, setLoading] = useState(false);
  const [diagnosing, setDiagnosing] = useState(false);
  const [fixing, setFixing] = useState(false);
  const [fixProgress, setFixProgress] = useState(0);

  useEffect(() => {
    fetchSystemInfo();
  }, []);

  const fetchSystemInfo = async () => {
    setLoading(true);
    try {
      const response = await fetch('/api/system');
      const data = await response.json();
      if (data.success) {
        setSystemInfo(data.systemInfo);
      }
    } catch (error) {
      console.error('Failed to fetch system info:', error);
    } finally {
      setLoading(false);
    }
  };

  const runDiagnosis = async () => {
    setDiagnosing(true);
    try {
      const issueDescription = "System running slow, high network latency detected";
      const response = await fetch('/api/diagnose', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          issueDescription,
          systemInfo
        }),
      });
      const data = await response.json();
      if (data.success) {
        setDiagnosis(data.diagnosis);
      }
    } catch (error) {
      console.error('Failed to run diagnosis:', error);
    } finally {
      setDiagnosing(false);
    }
  };

  const executeFix = async (fixId: string) => {
    setFixing(true);
    setFixProgress(0);
    
    // Simulate progress
    const progressInterval = setInterval(() => {
      setFixProgress(prev => {
        if (prev >= 100) {
          clearInterval(progressInterval);
          return 100;
        }
        return prev + 10;
      });
    }, 300);

    try {
      const response = await fetch('/api/fix', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          fixId,
          systemInfo,
          userConsent: true
        }),
      });
      const data = await response.json();
      if (data.success) {
        // Show success message
        setTimeout(() => {
          setFixing(false);
          setFixProgress(0);
          fetchSystemInfo(); // Refresh system info after fix
        }, 1000);
      }
    } catch (error) {
      console.error('Failed to execute fix:', error);
      setFixing(false);
      setFixProgress(0);
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'high': return 'bg-red-500';
      case 'medium': return 'bg-yellow-500';
      case 'low': return 'bg-blue-500';
      default: return 'bg-gray-500';
    }
  };

  const getPerformanceColor = (usage: number) => {
    if (usage > 80) return 'text-red-600';
    if (usage > 60) return 'text-yellow-600';
    return 'text-green-600';
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <RefreshCw className="w-8 h-8 animate-spin" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 p-4">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8">
          <h1 className="text-3xl font-bold mb-2">FixItAI Dashboard</h1>
          <p className="text-gray-600">Monitor your system health and manage AI-powered repairs</p>
        </div>

        <Tabs defaultValue="overview" className="space-y-6">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="diagnosis">Diagnosis</TabsTrigger>
            <TabsTrigger value="repairs">Repairs</TabsTrigger>
            <TabsTrigger value="history">History</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-6">
            {/* System Status Cards */}
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">CPU Usage</CardTitle>
                  <Cpu className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className={`text-2xl font-bold ${getPerformanceColor(systemInfo?.performance.cpuUsage || 0)}`}>
                    {systemInfo?.performance.cpuUsage}%
                  </div>
                  <Progress value={systemInfo?.performance.cpuUsage || 0} className="mt-2" />
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Memory Usage</CardTitle>
                  <MemoryStick className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className={`text-2xl font-bold ${getPerformanceColor(systemInfo?.performance.memoryUsage || 0)}`}>
                    {systemInfo?.performance.memoryUsage}%
                  </div>
                  <Progress value={systemInfo?.performance.memoryUsage || 0} className="mt-2" />
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Disk Usage</CardTitle>
                  <HardDrive className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className={`text-2xl font-bold ${getPerformanceColor(systemInfo?.performance.diskUsage || 0)}`}>
                    {systemInfo?.performance.diskUsage}%
                  </div>
                  <Progress value={systemInfo?.performance.diskUsage || 0} className="mt-2" />
                </CardContent>
              </Card>

              <Card>
                <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                  <CardTitle className="text-sm font-medium">Network Latency</CardTitle>
                  <Network className="h-4 w-4 text-muted-foreground" />
                </CardHeader>
                <CardContent>
                  <div className={`text-2xl font-bold ${getPerformanceColor(systemInfo?.performance.networkLatency || 0)}`}>
                    {systemInfo?.performance.networkLatency}ms
                  </div>
                  <p className="text-xs text-muted-foreground mt-2">
                    {systemInfo?.network.status}
                  </p>
                </CardContent>
              </Card>
            </div>

            {/* System Information */}
            <div className="grid md:grid-cols-2 gap-6">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Monitor className="w-5 h-5" />
                    System Information
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div>
                    <label className="text-sm font-medium text-gray-500">Operating System</label>
                    <p className="text-sm">{systemInfo?.os.name} {systemInfo?.os.version}</p>
                  </div>
                  <div>
                    <label className="text-sm font-medium text-gray-500">Processor</label>
                    <p className="text-sm">{systemInfo?.hardware.cpu}</p>
                  </div>
                  <div>
                    <label className="text-sm font-medium text-gray-500">Memory</label>
                    <p className="text-sm">{systemInfo?.hardware.ram}</p>
                  </div>
                  <div>
                    <label className="text-sm font-medium text-gray-500">Storage</label>
                    <p className="text-sm">{systemInfo?.hardware.storage}</p>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <AlertTriangle className="w-5 h-5" />
                    Active Issues
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {systemInfo?.issues && systemInfo.issues.length > 0 ? (
                    <div className="space-y-3">
                      {systemInfo.issues.map((issue) => (
                        <div key={issue.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                          <div className="flex-1">
                            <p className="text-sm font-medium">{issue.description}</p>
                            <p className="text-xs text-gray-500">{new Date(issue.timestamp).toLocaleString()}</p>
                          </div>
                          <Badge className={`${getSeverityColor(issue.severity)} text-white`}>
                            {issue.severity}
                          </Badge>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="text-center py-8">
                      <CheckCircle className="w-12 h-12 text-green-600 mx-auto mb-2" />
                      <p className="text-sm text-gray-600">No issues detected</p>
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="diagnosis" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>AI Diagnosis</CardTitle>
                <CardDescription>
                  Let FixItAI analyze your system for issues and provide intelligent solutions
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <Button 
                  onClick={runDiagnosis} 
                  disabled={diagnosing}
                  className="w-full"
                >
                  {diagnosing ? (
                    <>
                      <RefreshCw className="w-4 h-4 mr-2 animate-spin" />
                      Analyzing System...
                    </>
                  ) : (
                    <>
                      <Activity className="w-4 h-4 mr-2" />
                      Run AI Diagnosis
                    </>
                  )}
                </Button>

                {diagnosis && (
                  <div className="space-y-4">
                    <Alert>
                      <CheckCircle className="h-4 w-4" />
                      <AlertDescription>
                        <strong>Problem:</strong> {diagnosis.problem}
                      </AlertDescription>
                    </Alert>

                    <div className="grid md:grid-cols-2 gap-4">
                      <div>
                        <h4 className="font-semibold mb-2">Root Cause</h4>
                        <p className="text-sm text-gray-600">{diagnosis.rootCause}</p>
                      </div>
                      <div>
                        <h4 className="font-semibold mb-2">Solution Steps</h4>
                        <ul className="text-sm text-gray-600 space-y-1">
                          {diagnosis.solution.map((step, index) => (
                            <li key={index} className="flex items-start gap-2">
                              <span className="text-blue-600 font-medium">{index + 1}.</span>
                              <span>{step}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    </div>

                    <div className="flex items-center justify-between pt-4 border-t">
                      <div className="flex items-center gap-4">
                        <div>
                          <span className="text-sm text-gray-500">Confidence:</span>
                          <span className="ml-2 font-medium">{diagnosis.confidence}/10</span>
                        </div>
                        <div>
                          <span className="text-sm text-gray-500">Estimated Time:</span>
                          <span className="ml-2 font-medium">{diagnosis.estimatedTime}</span>
                        </div>
                        <Badge variant="outline">{diagnosis.category}</Badge>
                      </div>
                      <Button onClick={() => executeFix('network-reset')}>
                        Apply Fix
                      </Button>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="repairs" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Available Repairs</CardTitle>
                <CardDescription>
                  Quick fixes for common system issues
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid md:grid-cols-2 gap-4">
                  <Card className="cursor-pointer hover:shadow-md transition-shadow">
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Wifi className="w-5 h-5 text-blue-600" />
                        Network Reset
                      </CardTitle>
                      <CardDescription>
                        Reset TCP/IP stack and network components
                      </CardDescription>
                    </CardHeader>
                    <CardContent>
                      <div className="flex items-center justify-between">
                        <Badge variant="outline">Low Risk</Badge>
                        <Button 
                          size="sm" 
                          onClick={() => executeFix('network-reset')}
                          disabled={fixing}
                        >
                          {fixing ? 'Fixing...' : 'Apply'}
                        </Button>
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="cursor-pointer hover:shadow-md transition-shadow">
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Settings className="w-5 h-5 text-green-600" />
                        Driver Repair
                      </CardTitle>
                      <CardDescription>
                        Reinstall problematic device drivers
                      </CardDescription>
                    </CardHeader>
                    <CardContent>
                      <div className="flex items-center justify-between">
                        <Badge variant="outline">Medium Risk</Badge>
                        <Button 
                          size="sm" 
                          onClick={() => executeFix('driver-reinstall')}
                          disabled={fixing}
                        >
                          {fixing ? 'Fixing...' : 'Apply'}
                        </Button>
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="cursor-pointer hover:shadow-md transition-shadow">
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Shield className="w-5 h-5 text-purple-600" />
                        System File Repair
                      </CardTitle>
                      <CardDescription>
                        Scan and repair corrupted system files
                      </CardDescription>
                    </CardHeader>
                    <CardContent>
                      <div className="flex items-center justify-between">
                        <Badge variant="outline">Low Risk</Badge>
                        <Button 
                          size="sm" 
                          onClick={() => executeFix('system-file-check')}
                          disabled={fixing}
                        >
                          {fixing ? 'Fixing...' : 'Apply'}
                        </Button>
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="cursor-pointer hover:shadow-md transition-shadow">
                    <CardHeader>
                      <CardTitle className="flex items-center gap-2">
                        <Database className="w-5 h-5 text-red-600" />
                        Malware Scan
                      </CardTitle>
                      <CardDescription>
                        Scan and remove malware threats
                      </CardDescription>
                    </CardHeader>
                    <CardContent>
                      <div className="flex items-center justify-between">
                        <Badge variant="outline">Medium Risk</Badge>
                        <Button 
                          size="sm" 
                          onClick={() => executeFix('malware-scan')}
                          disabled={fixing}
                        >
                          {fixing ? 'Fixing...' : 'Apply'}
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                </div>

                {fixing && (
                  <div className="mt-6">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium">Fix Progress</span>
                      <span className="text-sm text-gray-500">{fixProgress}%</span>
                    </div>
                    <Progress value={fixProgress} className="h-2" />
                    <p className="text-sm text-gray-600 mt-2">
                      Applying fix... Please do not turn off your system.
                    </p>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="history">
            <Card>
              <CardHeader>
                <CardTitle>Repair History</CardTitle>
                <CardDescription>
                  Track all repairs and system changes
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="text-center py-8">
                  <Activity className="w-12 h-12 text-gray-400 mx-auto mb-2" />
                  <p className="text-gray-600">No repair history available</p>
                  <p className="text-sm text-gray-500 mt-1">
                    Your repair history will appear here after you run your first fix
                  </p>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}