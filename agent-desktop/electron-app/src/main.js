const { app, BrowserWindow, ipcMain, screen, globalShortcut } = require('electron');
const path = require('path');
const WebSocket = require('ws');
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');

let mainWindow;
let wsConnection = null;
let isCapturing = false;
let pythonBridge = null;

// Hub server configuration
const HUB_SERVER = 'ws://localhost:8000';
const AGENT_ID = `agent-${os.hostname()}-${Date.now()}`;

function createWindow() {
  const { width, height } = screen.getPrimaryDisplay().workAreaSize;
  
  mainWindow = new BrowserWindow({
    width: Math.min(1200, width - 100),
    height: Math.min(800, height - 100),
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false,
      enableRemoteModule: true
    },
    icon: path.join(__dirname, 'assets/icon.png'),
    show: false
  });

  // Load the app
  if (process.env.NODE_ENV === 'development') {
    mainWindow.loadURL('http://localhost:3000');
    mainWindow.webContents.openDevTools();
  } else {
    mainWindow.loadFile(path.join(__dirname, 'renderer/index.html'));
  }

  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

function initializePythonBridge() {
  const pythonScript = path.join(__dirname, '../../native-bridge/bridge.py');
  
  pythonBridge = spawn('python3', [pythonScript]);
  
  pythonBridge.stdout.on('data', (data) => {
    console.log('Python bridge output:', data.toString());
  });
  
  pythonBridge.stderr.on('data', (data) => {
    console.error('Python bridge error:', data.toString());
  });
  
  pythonBridge.on('close', (code) => {
    console.log(`Python bridge exited with code ${code}`);
  });
}

function connectToHub() {
  try {
    wsConnection = new WebSocket(`${HUB_SERVER}/api/v1/agents/${AGENT_ID}/ws`);
    
    wsConnection.on('open', () => {
      console.log('Connected to FixItAI Hub');
      registerAgent();
    });
    
    wsConnection.on('message', (data) => {
      const message = JSON.parse(data);
      handleHubMessage(message);
    });
    
    wsConnection.on('close', () => {
      console.log('Disconnected from hub, attempting to reconnect...');
      setTimeout(connectToHub, 5000);
    });
    
    wsConnection.on('error', (error) => {
      console.error('WebSocket error:', error);
    });
    
  } catch (error) {
    console.error('Failed to connect to hub:', error);
    setTimeout(connectToHub, 5000);
  }
}

function registerAgent() {
  const registration = {
    os_type: os.platform(),
    os_version: os.release(),
    capabilities: ['screen-capture', 'system-info', 'fix-execution'],
    version: app.getVersion()
  };
  
  const message = {
    type: 'register',
    data: registration
  };
  
  wsConnection.send(JSON.stringify(message));
}

function handleHubMessage(message) {
  console.log('Received message from hub:', message);
  
  switch (message.type) {
    case 'diagnose':
      handleDiagnosisRequest(message.data);
      break;
    case 'execute_fix':
      handleFixExecution(message.data);
      break;
    case 'capture_screen':
      handleScreenCapture(message.data);
      break;
    case 'system_info':
      handleSystemInfoRequest(message.data);
      break;
    default:
      console.log('Unknown message type:', message.type);
  }
}

async function handleDiagnosisRequest(data) {
  try {
    const systemInfo = await getSystemInfo();
    const screenshot = await captureScreen();
    
    const diagnosisData = {
      agent_id: AGENT_ID,
      issue_description: data.issue_description,
      system_info: systemInfo,
      screenshot_data: screenshot
    };
    
    // Send to hub for analysis
    const response = await fetch(`${HUB_SERVER}/api/v1/diagnostics/analyze`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(diagnosisData)
    });
    
    const result = await response.json();
    
    // Send result back to renderer
    if (mainWindow) {
      mainWindow.webContents.send('diagnosis-result', result);
    }
    
  } catch (error) {
    console.error('Diagnosis failed:', error);
  }
}

async function handleFixExecution(data) {
  try {
    const { fix_id, parameters } = data;
    
    // Send fix execution to Python bridge
    const fixCommand = {
      type: 'execute_fix',
      fix_id: fix_id,
      parameters: parameters
    };
    
    pythonBridge.stdin.write(JSON.stringify(fixCommand) + '\n');
    
    // Wait for completion (in real implementation, would handle progress updates)
    const result = await new Promise((resolve) => {
      pythonBridge.stdout.once('data', (data) => {
        resolve(JSON.parse(data.toString()));
      });
    });
    
    // Send result back to hub
    wsConnection.send(JSON.stringify({
      type: 'fix_result',
      data: {
        execution_id: data.execution_id,
        result: result
      }
    }));
    
    // Send result to renderer
    if (mainWindow) {
      mainWindow.webContents.send('fix-result', result);
    }
    
  } catch (error) {
    console.error('Fix execution failed:', error);
  }
}

async function handleScreenCapture(data) {
  try {
    const screenshot = await captureScreen();
    
    wsConnection.send(JSON.stringify({
      type: 'screenshot_result',
      data: {
        capture_id: data.capture_id,
        screenshot_data: screenshot
      }
    }));
    
  } catch (error) {
    console.error('Screen capture failed:', error);
  }
}

async function handleSystemInfoRequest(data) {
  try {
    const systemInfo = await getSystemInfo();
    
    wsConnection.send(JSON.stringify({
      type: 'system_info_result',
      data: systemInfo
    }));
    
  } catch (error) {
    console.error('System info request failed:', error);
  }
}

async function captureScreen() {
  // This would use actual screen capture libraries
  // For now, return mock data
  return 'base64-encoded-screenshot-data';
}

async function getSystemInfo() {
  const platform = os.platform();
  const systemInfo = {
    os: {
      name: platform,
      version: os.release(),
      arch: os.arch()
    },
    hardware: {
      cpu: os.cpus()[0].model,
      memory: `${Math.round(os.totalmem() / 1024 / 1024 / 1024)} GB`,
      cores: os.cpus().length
    },
    network: {
      hostname: os.hostname(),
      interfaces: os.networkInterfaces()
    },
    uptime: os.uptime()
  };
  
  return systemInfo;
}

// IPC handlers for renderer process
ipcMain.handle('start-diagnosis', async (event, issueDescription) => {
  const data = {
    issue_description: issueDescription
  };
  await handleDiagnosisRequest(data);
});

ipcMain.handle('execute-fix', async (event, fixId, parameters) => {
  const data = {
    fix_id: fixId,
    parameters: parameters,
    execution_id: `exec-${Date.now()}`
  };
  await handleFixExecution(data);
});

ipcMain.handle('get-system-info', async () => {
  return await getSystemInfo();
});

ipcMain.handle('capture-screen', async () => {
  return await captureScreen();
});

ipcMain.handle('toggle-screen-capture', async (event, enabled) => {
  isCapturing = enabled;
  if (enabled) {
    // Start periodic screen capture
    startPeriodicCapture();
  } else {
    // Stop periodic capture
    stopPeriodicCapture();
  }
});

function startPeriodicCapture() {
  if (!isCapturing) return;
  
  // Capture screen every 5 seconds
  setTimeout(async () => {
    if (isCapturing) {
      const screenshot = await captureScreen();
      
      wsConnection.send(JSON.stringify({
        type: 'periodic_screenshot',
        data: {
          timestamp: Date.now(),
          screenshot_data: screenshot
        }
      }));
      
      startPeriodicCapture();
    }
  }, 5000);
}

function stopPeriodicCapture() {
  isCapturing = false;
}

// App lifecycle
app.whenReady().then(() => {
  createWindow();
  initializePythonBridge();
  connectToHub();
  
  // Register global shortcuts
  globalShortcut.register('CommandOrControl+Shift+F', () => {
    if (mainWindow) {
      if (mainWindow.isVisible()) {
        mainWindow.hide();
      } else {
        mainWindow.show();
      }
    }
  });
  
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('will-quit', () => {
  globalShortcut.unregisterAll();
  
  if (pythonBridge) {
    pythonBridge.kill();
  }
  
  if (wsConnection) {
    wsConnection.close();
  }
});