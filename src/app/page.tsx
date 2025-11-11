'use client';

import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Progress } from '@/components/ui/progress';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Monitor, 
  Shield, 
  Zap, 
  Smartphone, 
  Laptop, 
  Wifi, 
  AlertTriangle, 
  CheckCircle, 
  Clock,
  Users,
  Building,
  Star,
  ArrowRight,
  Play,
  Pause,
  RotateCcw,
  Bot,
  Eye,
  Wrench,
  CheckSquare,
  Lock,
  Database,
  Cloud,
  Terminal,
  Settings,
  Activity,
  Heart,
  Award,
  Calendar
} from 'lucide-react';

export default function Home() {
  const [isSimulating, setIsSimulating] = useState(false);
  const [diagnosisProgress, setDiagnosisProgress] = useState(0);
  const [fixProgress, setFixProgress] = useState(0);
  const [currentStep, setCurrentStep] = useState(0);

  const features = [
    {
      icon: <Eye className="w-8 h-8 text-blue-600" />,
      title: "Screen Observation",
      description: "AI captures and analyzes your screen in real-time to detect issues"
    },
    {
      icon: <Bot className="w-8 h-8 text-green-600" />,
      title: "AI Diagnosis",
      description: "Advanced LLM and computer vision identify the root cause of problems"
    },
    {
      icon: <Wrench className="w-8 h-8 text-orange-600" />,
      title: "Auto-Fix",
      description: "Executes precise repairs with rollback protection and safety checks"
    },
    {
      icon: <CheckSquare className="w-8 h-8 text-purple-600" />,
      title: "Verification",
      description: "Confirms fixes are successful and system is fully restored"
    }
  ];

  const pricingTiers = [
    {
      name: "Pay-per-fix",
      price: "₹199",
      period: "per fix",
      description: "Perfect for occasional issues",
      features: ["AI-powered diagnosis", "Auto-fix execution", "Rollback protection", "Email support"],
      popular: false,
      icon: <Zap className="w-6 h-6" />
    },
    {
      name: "Subscription",
      price: "₹499",
      period: "per month",
      description: "Unlimited fixes with priority support",
      features: ["Unlimited fixes", "Priority queue", "24/7 support", "System health monitoring", "Mobile app access"],
      popular: true,
      icon: <Star className="w-6 h-6" />
    },
    {
      name: "Pro Partner",
      price: "₹299",
      period: "per system",
      description: "For IT service providers",
      features: ["Bulk licensing", "White-label option", "Partner dashboard", "Training materials", "Revenue sharing"],
      popular: false,
      icon: <Users className="w-6 h-6" />
    },
    {
      name: "Enterprise",
      price: "Custom",
      period: "",
      description: "For large organizations",
      features: ["Custom SLA", "Dedicated support", "On-premise deployment", "API access", "Custom integrations"],
      popular: false,
      icon: <Building className="w-6 h-6" />
    }
  ];

  const securityFeatures = [
    {
      icon: <Lock className="w-6 h-6 text-blue-600" />,
      title: "End-to-End Encryption",
      description: "All screen data and communications are encrypted with TLS"
    },
    {
      icon: <Shield className="w-6 h-6 text-green-600" />,
      title: "Sandbox Execution",
      description: "Fixes run in isolated environments with automatic rollback"
    },
    {
      icon: <Database className="w-6 h-6 text-purple-600" />,
      title: "No Data Storage",
      description: "Screen data is analyzed in-memory and never stored"
    },
    {
      icon: <Activity className="w-6 h-6 text-orange-600" />,
      title: "Audit Logging",
      description: "Complete audit trail of all actions and decisions"
    }
  ];

  const workflowSteps = [
    {
      step: 1,
      title: "Screen Capture",
      description: "Secure screen access with WebRTC",
      icon: <Monitor className="w-8 h-8" />
    },
    {
      step: 2,
      title: "AI Analysis",
      description: "Computer vision + OCR + LLM diagnosis",
      icon: <Bot className="w-8 h-8" />
    },
    {
      step: 3,
      title: "Smart Repair",
      description: "Execute signed fix packages",
      icon: <Wrench className="w-8 h-8" />
    },
    {
      step: 4,
      title: "Verify & Learn",
      description: "Confirm success and improve AI models",
      icon: <CheckSquare className="w-8 h-8" />
    }
  ];

  const startSimulation = () => {
    setIsSimulating(true);
    setCurrentStep(0);
    setDiagnosisProgress(0);
    setFixProgress(0);
    
    // Simulate diagnosis progress
    const diagnosisInterval = setInterval(() => {
      setDiagnosisProgress(prev => {
        if (prev >= 100) {
          clearInterval(diagnosisInterval);
          setCurrentStep(1);
          // Start fix progress
          const fixInterval = setInterval(() => {
            setFixProgress(prev => {
              if (prev >= 100) {
                clearInterval(fixInterval);
                setCurrentStep(2);
                setTimeout(() => {
                  setIsSimulating(false);
                  setCurrentStep(0);
                  setDiagnosisProgress(0);
                  setFixProgress(0);
                }, 2000);
                return 100;
              }
              return prev + 10;
            });
          }, 200);
          return 100;
        }
        return prev + 10;
      });
    }, 200);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-r from-blue-600 to-purple-700 text-white">
        <div className="absolute inset-0 bg-black opacity-10"></div>
        <div className="relative container mx-auto px-4 py-20 lg:py-32">
          <div className="text-center max-w-4xl mx-auto">
            <div className="flex justify-center mb-6">
              <div className="bg-white/20 backdrop-blur-sm rounded-full p-4">
                <Heart className="w-12 h-12 text-white" />
              </div>
            </div>
            <h1 className="text-5xl lg:text-7xl font-bold mb-6">
              FixItAI
            </h1>
            <p className="text-xl lg:text-2xl mb-8 text-blue-100">
              Self-Healing Tech Assistant — AI that watches, diagnoses, and fixes your tech problems automatically
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Button size="lg" className="bg-white text-blue-600 hover:bg-blue-50 text-lg px-8 py-4">
                Get Started Free
                <ArrowRight className="ml-2 w-5 h-5" />
              </Button>
              <Button size="lg" variant="outline" className="border-white text-white hover:bg-white hover:text-blue-600 text-lg px-8 py-4">
                Watch Demo
                <Play className="ml-2 w-5 h-5" />
              </Button>
              <Button size="lg" variant="outline" className="border-white text-white hover:bg-white hover:text-blue-600 text-lg px-8 py-4" asChild>
                <a href="/dashboard">
                  View Dashboard
                  <Monitor className="ml-2 w-5 h-5" />
                </a>
              </Button>
            </div>
            <div className="flex flex-wrap justify-center gap-2">
              <Badge variant="secondary" className="bg-white/20 text-white border-white/30">
                <Monitor className="w-4 h-4 mr-1" /> Windows
              </Badge>
              <Badge variant="secondary" className="bg-white/20 text-white border-white/30">
                <Laptop className="w-4 h-4 mr-1" /> macOS
              </Badge>
              <Badge variant="secondary" className="bg-white/20 text-white border-white/30">
                <Smartphone className="w-4 h-4 mr-1" /> Android
              </Badge>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold mb-4">How FixItAI Works</h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Our AI-powered system automatically detects, diagnoses, and resolves technical issues across all your devices
            </p>
          </div>
          
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
            {features.map((feature, index) => (
              <Card key={index} className="text-center hover:shadow-lg transition-shadow">
                <CardHeader>
                  <div className="flex justify-center mb-4">
                    {feature.icon}
                  </div>
                  <CardTitle className="text-xl">{feature.title}</CardTitle>
                </CardHeader>
                <CardContent>
                  <CardDescription className="text-base">
                    {feature.description}
                  </CardDescription>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Workflow Visualization */}
      <section className="py-20 bg-gray-50">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold mb-4">AI-Powered Workflow</h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Watch how FixItAI transforms tech support from reactive to proactive
            </p>
          </div>

          <div className="max-w-6xl mx-auto">
            <div className="grid md:grid-cols-4 gap-8">
              {workflowSteps.map((step, index) => (
                <div key={index} className="text-center">
                  <div className={`relative mb-6 ${index < workflowSteps.length - 1 ? 'md:after:content-[""] md:after:absolute md:after:top-12 md:after:left-3/4 md:after:w-1/2 md:after:h-0.5 md:after:bg-gray-300' : ''}`}>
                    <div className={`w-24 h-24 mx-auto rounded-full flex items-center justify-center text-white text-2xl font-bold ${
                      currentStep >= index ? 'bg-blue-600' : 'bg-gray-300'
                    }`}>
                      {step.icon}
                    </div>
                  </div>
                  <h3 className="text-xl font-semibold mb-2">{step.title}</h3>
                  <p className="text-gray-600">{step.description}</p>
                </div>
              ))}
            </div>

            {/* Live Demo Simulation */}
            <Card className="mt-12">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Activity className="w-5 h-5" />
                  Live Demo Simulation
                </CardTitle>
                <CardDescription>
                  See FixItAI in action with this simulated repair session
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-6">
                  <div className="flex justify-center">
                    <Button 
                      onClick={startSimulation} 
                      disabled={isSimulating}
                      className="flex items-center gap-2"
                    >
                      {isSimulating ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
                      {isSimulating ? 'Simulation Running...' : 'Start Simulation'}
                    </Button>
                  </div>

                  {isSimulating && (
                    <div className="space-y-4">
                      <Alert>
                        <AlertTriangle className="h-4 w-4" />
                        <AlertDescription>
                          {currentStep === 0 && "🔍 Analyzing screen for issues..."}
                          {currentStep === 1 && "🔧 Executing repair procedures..."}
                          {currentStep === 2 && "✅ Fix completed successfully!"}
                        </AlertDescription>
                      </Alert>

                      <div className="space-y-2">
                        <div className="flex justify-between text-sm">
                          <span>Diagnosis Progress</span>
                          <span>{diagnosisProgress}%</span>
                        </div>
                        <Progress value={diagnosisProgress} className="h-2" />
                      </div>

                      {currentStep >= 1 && (
                        <div className="space-y-2">
                          <div className="flex justify-between text-sm">
                            <span>Fix Execution</span>
                            <span>{fixProgress}%</span>
                          </div>
                          <Progress value={fixProgress} className="h-2" />
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </section>

      {/* Pricing Section */}
      <section className="py-20">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold mb-4">Choose Your Plan</h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Flexible pricing for individuals, businesses, and partners
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8 max-w-7xl mx-auto">
            {pricingTiers.map((tier, index) => (
              <Card key={index} className={`relative ${tier.popular ? 'border-blue-500 shadow-lg' : ''}`}>
                {tier.popular && (
                  <div className="absolute -top-4 left-1/2 transform -translate-x-1/2">
                    <Badge className="bg-blue-600 text-white px-4 py-1">
                      <Star className="w-4 h-4 mr-1" />
                      Most Popular
                    </Badge>
                  </div>
                )}
                <CardHeader className="text-center pt-8">
                  <div className="flex justify-center mb-4">
                    {tier.icon}
                  </div>
                  <CardTitle className="text-2xl">{tier.name}</CardTitle>
                  <div className="mt-4">
                    <span className="text-4xl font-bold">{tier.price}</span>
                    <span className="text-gray-600">/{tier.period}</span>
                  </div>
                  <CardDescription>{tier.description}</CardDescription>
                </CardHeader>
                <CardContent>
                  <ul className="space-y-3 mb-6">
                    {tier.features.map((feature, featureIndex) => (
                      <li key={featureIndex} className="flex items-center gap-2">
                        <CheckCircle className="w-4 h-4 text-green-600" />
                        <span className="text-sm">{feature}</span>
                      </li>
                    ))}
                  </ul>
                  <Button 
                    className={`w-full ${tier.popular ? 'bg-blue-600 hover:bg-blue-700' : ''}`}
                    variant={tier.popular ? 'default' : 'outline'}
                  >
                    Get Started
                  </Button>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Security Section */}
      <section className="py-20 bg-gray-50">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-4xl font-bold mb-4">Security & Privacy First</h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Enterprise-grade security with privacy by design
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8 max-w-6xl mx-auto">
            {securityFeatures.map((feature, index) => (
              <Card key={index} className="text-center">
                <CardHeader>
                  <div className="flex justify-center mb-4">
                    {feature.icon}
                  </div>
                  <CardTitle className="text-xl">{feature.title}</CardTitle>
                </CardHeader>
                <CardContent>
                  <CardDescription className="text-base">
                    {feature.description}
                  </CardDescription>
                </CardContent>
              </Card>
            ))}
          </div>

          <div className="mt-16 max-w-4xl mx-auto">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Shield className="w-5 h-5" />
                  Security Compliance
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid md:grid-cols-3 gap-6 text-center">
                  <div>
                    <div className="text-3xl font-bold text-blue-600 mb-2">GDPR</div>
                    <p className="text-sm text-gray-600">Data protection compliant</p>
                  </div>
                  <div>
                    <div className="text-3xl font-bold text-green-600 mb-2">SOC 2</div>
                    <p className="text-sm text-gray-600">Enterprise security certified</p>
                  </div>
                  <div>
                    <div className="text-3xl font-bold text-purple-600 mb-2">ISO 27001</div>
                    <p className="text-sm text-gray-600">Information security management</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-gradient-to-r from-blue-600 to-purple-700 text-white">
        <div className="container mx-auto px-4 text-center">
          <h2 className="text-4xl font-bold mb-6">
            Ready to Experience Self-Healing Tech Support?
          </h2>
          <p className="text-xl mb-8 text-blue-100 max-w-2xl mx-auto">
            Join thousands of users who never have to deal with tech issues alone again
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Button size="lg" className="bg-white text-blue-600 hover:bg-blue-50 text-lg px-8 py-4">
              Start Free Trial
              <ArrowRight className="ml-2 w-5 h-5" />
            </Button>
            <Button size="lg" variant="outline" className="border-white text-white hover:bg-white hover:text-blue-600 text-lg px-8 py-4">
              Schedule Demo
              <Calendar className="ml-2 w-5 h-5" />
            </Button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-12">
        <div className="container mx-auto px-4">
          <div className="grid md:grid-cols-4 gap-8 mb-8">
            <div>
              <div className="flex items-center gap-2 mb-4">
                <Heart className="w-6 h-6 text-blue-400" />
                <span className="text-xl font-bold">FixItAI</span>
              </div>
              <p className="text-gray-400">
                Self-healing tech assistant for the modern world
              </p>
            </div>
            <div>
              <h3 className="font-semibold mb-4">Product</h3>
              <ul className="space-y-2 text-gray-400">
                <li><a href="#" className="hover:text-white">Features</a></li>
                <li><a href="#" className="hover:text-white">Pricing</a></li>
                <li><a href="#" className="hover:text-white">Security</a></li>
                <li><a href="#" className="hover:text-white">Roadmap</a></li>
              </ul>
            </div>
            <div>
              <h3 className="font-semibold mb-4">Company</h3>
              <ul className="space-y-2 text-gray-400">
                <li><a href="#" className="hover:text-white">About</a></li>
                <li><a href="#" className="hover:text-white">Blog</a></li>
                <li><a href="#" className="hover:text-white">Careers</a></li>
                <li><a href="#" className="hover:text-white">Contact</a></li>
              </ul>
            </div>
            <div>
              <h3 className="font-semibold mb-4">Support</h3>
              <ul className="space-y-2 text-gray-400">
                <li><a href="#" className="hover:text-white">Help Center</a></li>
                <li><a href="#" className="hover:text-white">Documentation</a></li>
                <li><a href="#" className="hover:text-white">API Status</a></li>
                <li><a href="#" className="hover:text-white">Community</a></li>
              </ul>
            </div>
          </div>
          <div className="border-t border-gray-800 pt-8 text-center text-gray-400">
            <p>&copy; 2024 FixItAI. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  );
}