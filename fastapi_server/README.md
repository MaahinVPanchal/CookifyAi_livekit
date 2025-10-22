# Bedrock FastAPI Server

This FastAPI server provides a REST API interface to interact with AWS Bedrock Agent, designed to work with the agents-playground Chat tab.

## Features

- **POST /api/query**: Send queries to Bedrock Agent
- **GET /api/health**: Health check endpoint
- **POST /api/reset-session**: Reset the current Bedrock session
- **CORS enabled**: Works with frontend applications
- **Session management**: Maintains conversation context

## Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment variables**:
   Make sure your `.env` file (in the parent directory) contains:
   ```
   AWS_ACCESS_KEY_ID=your_access_key
   AWS_SECRET_ACCESS_KEY=your_secret_key
   AWS_REGION=us-east-1
   BEDROCK_AGENT_ID=ERPMYYP4DB
   BEDROCK_AGENT_ALIAS_ID=TSTALIASID
   ```

3. **Start the server**:
   ```bash
   python start_server.py
   ```
   
   Or directly with uvicorn:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

## API Endpoints

### POST /api/query
Send a query to the Bedrock Agent.

**Request Body**:
```json
{
  "user_query": "How do I make pasta?"
}
```

**Response**:
```json
{
  "response": "To make pasta, you'll need...",
  "session_id": "cooking-session-abc123"
}
```

### GET /api/health
Check server health and Bedrock connection status.

**Response**:
```json
{
  "status": "healthy",
  "bedrock_initialized": true,
  "session_id": "cooking-session-abc123"
}
```

### POST /api/reset-session
Reset the current Bedrock session.

**Response**:
```json
{
  "message": "Session reset successfully",
  "old_session_id": "cooking-session-abc123"
}
```

## Integration with agents-playground

The server is designed to work with the "Chat" tab in the agents-playground frontend. The chat interface will:

1. Send user messages to `/api/query`
2. Display responses from the Bedrock Agent
3. Maintain session continuity
4. Allow session reset when needed

## Error Handling

The server includes comprehensive error handling:
- Invalid requests return 400 status
- Server errors return 500 status with descriptive messages
- Bedrock connection issues are handled gracefully
- Session management errors trigger automatic recovery

## Development

- The server runs with auto-reload enabled in development mode
- Logs are configured at INFO level for debugging
- CORS is enabled for all origins (configure for production use)

## Production Considerations

For production deployment:
- Configure CORS origins properly
- Use environment-specific configuration
- Set up proper logging
- Consider rate limiting
- Use HTTPS
- Configure proper error monitoring