# Nova Services Integration

This enhanced FastAPI server integrates AWS Nova Sonic and Nova Reel models to provide three specialized services for food-related content generation.

## Services

### 1. Finishing Touch 🍽️
- **Purpose**: Get ingredient suggestions and finishing touches for your dishes
- **Input**: Image + optional text requirements
- **Output**: Text-based suggestions for ingredients, garnishing, seasoning, and presentation
- **Model**: AWS Nova Sonic

### 2. Plating 🎨
- **Purpose**: Generate plating style suggestions and presentation ideas
- **Input**: Image + optional style preferences
- **Output**: Two different plating style recommendations with detailed guidance
- **Model**: AWS Nova Sonic

### 3. Reel 🎬
- **Purpose**: Create engaging video content for social media reels
- **Input**: Image + optional context text
- **Output**: Generated video file (3-4 minutes processing time)
- **Model**: AWS Nova Reel

## Setup Instructions

### 1. Prerequisites
- Python 3.8+
- AWS Account with Bedrock access
- AWS credentials configured
- S3 bucket for file storage

### 2. Installation

```bash
# Install dependencies
pip install -r requirements_nova.txt

# Copy environment configuration
cp .env.nova.example .env

# Edit .env file with your configuration
# Update the following variables:
# - AWS_ACCESS_KEY_ID
# - AWS_SECRET_ACCESS_KEY
# - S3_BUCKET_NAME
# - NOVA_SONIC_MODEL_ID (your actual model ID)
# - NOVA_REEL_MODEL_ID (your actual model ID)
```

### 3. Setup Script
Run the automated setup script to verify your configuration:

```bash
python setup_nova.py
```

This script will:
- Install required packages
- Verify AWS credentials
- Check Bedrock access
- Create S3 bucket if needed
- Validate configuration

### 4. Start the Server

```bash
python main.py
```

The server will start on `http://localhost:8000`

## API Endpoints

### Finishing Touch
```http
POST /api/finishingtouch
Content-Type: multipart/form-data

image: [image file]
service: "finishingtouch"
text: "optional requirements"
```

### Plating
```http
POST /api/plating
Content-Type: multipart/form-data

image: [image file]
service: "plating"
text: "optional style preferences"
```

### Reel
```http
POST /api/reel
Content-Type: multipart/form-data

image: [image file]
service: "reel"
text: "optional context"
```

## Frontend Integration

The BedrockChatTile component has been enhanced with:
- Service selection buttons
- Image upload interface
- Progress indicators with animations
- Result display with image/video support

### Features:
- **Service Selection**: Three buttons for choosing the desired service
- **Image Upload**: Drag & drop or click to upload images
- **Text Input**: Optional text field for additional context
- **Progress Animation**: Loading states with service-specific messages
- **Result Display**: Shows generated content with images/videos

## Configuration

### Model IDs
Update these in your `.env` file with your actual Nova model IDs:
```env
NOVA_SONIC_MODEL_ID=your-actual-sonic-model-id
NOVA_REEL_MODEL_ID=your-actual-reel-model-id
```

### S3 Configuration
```env
S3_BUCKET_NAME=your-unique-bucket-name
AWS_DEFAULT_REGION=us-east-1
```

## Error Handling

The system includes comprehensive error handling for:
- Invalid image formats
- AWS service failures
- Model invocation errors
- S3 upload failures
- Network timeouts

## Performance Notes

- **Finishing Touch**: ~2-5 seconds
- **Plating**: ~2-5 seconds  
- **Reel**: ~3-4 minutes (video generation is resource-intensive)

## Security Considerations

- Images are temporarily processed and stored in S3
- Generated videos are stored with public read access
- Implement proper authentication for production use
- Consider implementing rate limiting
- Monitor AWS costs for model usage

## Troubleshooting

### Common Issues:

1. **AWS Credentials Error**
   - Ensure AWS credentials are properly configured
   - Check IAM permissions for Bedrock and S3

2. **Model Not Found**
   - Verify model IDs in .env file
   - Ensure models are available in your AWS region

3. **S3 Upload Failures**
   - Check bucket permissions
   - Verify bucket exists and is accessible

4. **Long Processing Times**
   - Reel generation takes 3-4 minutes (normal)
   - Check AWS service status if unusually slow

### Debug Mode:
Set logging level to DEBUG in main.py:
```python
logging.basicConfig(level=logging.DEBUG)
```

## Cost Optimization

- Monitor Bedrock model usage
- Implement caching for similar requests
- Set up CloudWatch alarms for cost monitoring
- Consider using smaller image sizes for processing

## Support

For issues related to:
- AWS Bedrock: Check AWS documentation
- Model availability: Contact AWS support
- Integration issues: Check the logs for detailed error messages