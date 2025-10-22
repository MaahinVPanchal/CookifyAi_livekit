# Bedrock LiveKit Integration

A real-time conversational AI system that integrates AWS Bedrock Agent with LiveKit for voice-based cooking guidance.

## Features

- **Voice Interaction**: Real-time speech-to-text and text-to-speech using AWS services
- **Specialized AI**: Uses AWS Bedrock PreparationAgent for cooking guidance
- **Session Management**: Handles conversation sessions with automatic timeout
- **Error Handling**: Robust error handling with retry logic and fallback responses
- **Configurable**: Easy configuration through environment variables

## Prerequisites

- Python 3.8+
- AWS Account with Bedrock Agent access
- LiveKit server (for deployment)

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure your environment variables in `.env`:
```bash
# Copy the example values and replace with your actual credentials
AWS_ACCESS_KEY_ID=your-aws-access-key-id
AWS_SECRET_ACCESS_KEY=your-aws-secret-access-key
AWS_REGION=us-east-1

# Bedrock Agent Configuration (already configured for PreparationAgent)
BEDROCK_AGENT_ID=ERPMYYP4DB
BEDROCK_AGENT_ARN=arn:aws:bedrock:us-east-1:717279715087:agent/ERPMYYP4DB
```

## Usage

### Running the Agent

```bash
python agent.py
```

### Configuration Options

The system supports various configuration options through environment variables:

- `SESSION_TIMEOUT`: Session timeout in seconds (default: 600)
- `RETRY_ATTEMPTS`: Number of retry attempts for failed requests (default: 3)
- `RETRY_DELAY`: Initial retry delay in seconds (default: 1.0)

## Architecture

The system consists of several key components:

- **BedrockAgentLLM**: Custom LLM implementation that interfaces with AWS Bedrock Agent
- **BedrockSessionManager**: Manages agent sessions and handles timeouts
- **BedrockConfig**: Configuration management with validation
- **Main Agent**: LiveKit agent that orchestrates all components

## AWS Services Used

- **Bedrock Agent**: For cooking guidance conversations
- **AWS STT**: Speech-to-text conversion (language: en-US)
- **AWS TTS**: Text-to-speech conversion (voice: Ruth, generative engine)

## Error Handling

The system includes comprehensive error handling:

- Authentication errors: Clear error messages without exposing credentials
- Network errors: Exponential backoff retry mechanism
- Session errors: Automatic session recreation
- Agent errors: Fallback responses for user-friendly experience

## Development

### Project Structure

```
bedrock_livekit/
├── config/           # Configuration management
├── agent/           # Agent implementation
├── models/          # Data models
└── utils/           # Utility functions

agent.py             # Main application entry point
requirements.txt     # Python dependencies
.env                # Environment configuration
```

### Adding New Features

1. Follow the existing patterns for error handling and logging
2. Use the configuration system for any new settings
3. Ensure proper session management for stateful operations
4. Add appropriate type hints and documentation

## Troubleshooting

### Common Issues

1. **Missing AWS Credentials**: Ensure all required environment variables are set
2. **Agent Not Found**: Verify the Bedrock Agent ID and ARN are correct
3. **Permission Errors**: Check that your AWS credentials have the necessary permissions
4. **Session Timeouts**: Adjust the `SESSION_TIMEOUT` value if needed

### Logging

The system uses structured logging. Check the logs for detailed error information and debugging.

## License

This project is licensed under the MIT License.