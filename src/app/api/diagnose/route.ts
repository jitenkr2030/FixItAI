import { NextRequest, NextResponse } from 'next/server';
import ZAI from 'z-ai-web-dev-sdk';

export async function POST(request: NextRequest) {
  try {
    const { issueDescription, systemInfo } = await request.json();

    if (!issueDescription) {
      return NextResponse.json(
        { error: 'Issue description is required' },
        { status: 400 }
      );
    }

    // Initialize ZAI SDK
    const zai = await ZAI.create();

    // Create a comprehensive prompt for AI diagnosis
    const prompt = `You are FixItAI, an expert technical support AI. Analyze the following issue and provide a detailed diagnosis:

Issue Description: ${issueDescription}

System Information: ${JSON.stringify(systemInfo, null, 2)}

Please provide:
1. Problem identification
2. Root cause analysis
3. Recommended solution steps
4. Confidence level (1-10)
5. Estimated time to fix

Format your response as JSON with the following structure:
{
  "problem": "Clear problem statement",
  "rootCause": "Detailed root cause analysis",
  "solution": ["Step 1", "Step 2", "Step 3"],
  "confidence": 8,
  "estimatedTime": "5-10 minutes",
  "category": "network|driver|software|hardware|system"
}`;

    const completion = await zai.chat.completions.create({
      messages: [
        {
          role: 'system',
          content: 'You are FixItAI, an expert technical support AI assistant that provides accurate, actionable diagnoses for computer issues.'
        },
        {
          role: 'user',
          content: prompt
        }
      ],
      temperature: 0.3,
      max_tokens: 1000
    });

    const aiResponse = completion.choices[0]?.message?.content;
    
    if (!aiResponse) {
      throw new Error('No response from AI');
    }

    // Try to parse the AI response as JSON, fallback to text if not valid JSON
    let diagnosis;
    try {
      diagnosis = JSON.parse(aiResponse);
    } catch (parseError) {
      // If AI response is not valid JSON, create a structured response
      diagnosis = {
        problem: "Issue detected",
        rootCause: aiResponse,
        solution: ["Please contact support for detailed assistance"],
        confidence: 7,
        estimatedTime: "Unknown",
        category: "general"
      };
    }

    return NextResponse.json({
      success: true,
      diagnosis,
      timestamp: new Date().toISOString(),
      requestId: crypto.randomUUID()
    });

  } catch (error) {
    console.error('Diagnosis API error:', error);
    return NextResponse.json(
      { 
        error: 'Failed to diagnose issue',
        details: error instanceof Error ? error.message : 'Unknown error'
      },
      { status: 500 }
    );
  }
}