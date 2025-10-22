# Nova Canvas Setup Guide

This guide will help you set up Amazon Nova Canvas for plating image generation.

## Prerequisites

1. AWS Account with Bedrock access
2. S3 bucket for storing generated images
3. Proper IAM permissions

## Step 1: IAM Policy Setup

You need to add Nova Canvas permissions to your IAM user/role. Use the policy in `nova_canvas_iam_policy.json`:

### Option A: Add to existing policy
If you already have a Bedrock policy, add these permissions:

```json
{
    "Sid": "BedrockNovaCanvasAccess",
    "Effect": "Allow",
    "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
    ],
    "Resource": [
        "arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-canvas-v1:0",
        "arn:aws:bedrock:us-west-2::foundation-model/amazon.nova-canvas-v1:0"
    ]
}
```

### Option B: Create new policy
1. Go to AWS IAM Console
2. Create new policy
3. Use JSON editor and paste the content from `nova_canvas_iam_policy.json`
4. Replace `your-bucket-name` with your actual S3 bucket name
5. Attach policy to your IAM user/role

## Step 2: Model Access Request

Nova Canvas might require model access approval:

1. Go to AWS Bedrock Console
2. Navigate to "Foundation models"
3. Find "Amazon Nova Canvas"
4. Click "Request model access" if needed
5. Wait for approval (usually instant for Nova models)

## Step 3: Environment Configuration

Update your `.env` file:

```env
# AWS Configuration
AWS_REGION=us-east-1
S3_BUCKET_NAME=your-actual-bucket-name

# Optional: Specific AWS credentials
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
```

## Step 4: Test the Setup

Run the test script:

```bash
python test_nova_services.py
```

This will test all services including the new plating image generation.

## API Endpoints

### 1. Enhanced Plating Service
```bash
curl -X POST "http://localhost:8000/api/plating" \
  -F "image=@your_food_image.jpg" \
  -F "service=plating" \
  -F "text=elegant modern style" \
  -F "generate_image=true"
```

### 2. Dedicated Plating Image Generation
```bash
curl -X POST "http://localhost:8000/api/generate-plating-image" \
  -F "image=@your_food_image.jpg" \
  -F "text=minimalist fine dining presentation"
```

## Response Format

Both endpoints return:

```json
{
  "response": "Text description of plating suggestions",
  "image_url": "https://your-bucket.s3.amazonaws.com/plating_xyz.png",
  "processing_time": 3.45
}
```

## Troubleshooting

### Common Issues

1. **Access Denied Error**
   - Check IAM permissions
   - Verify model access is approved
   - Ensure correct region (us-east-1)

2. **S3 Upload Failed**
   - Verify S3 bucket exists
   - Check S3 permissions in IAM policy
   - Ensure bucket name is correct in .env

3. **Model Not Found**
   - Verify model ID: `amazon.nova-canvas-v1:0`
   - Check if model is available in your region
   - Request model access if needed

### Debug Commands

Check health endpoint:
```bash
curl http://localhost:8000/api/health
```

This will show:
- Model availability
- S3 configuration
- Bedrock access status

## Cost Considerations

Nova Canvas pricing (approximate):
- Image generation: ~$0.040 per image
- Input image processing: ~$0.012 per image

Monitor your usage in AWS Cost Explorer.

## Best Practices

1. **Image Quality**: Use high-quality input images (min 512x512)
2. **Prompts**: Be specific about plating style and presentation
3. **Caching**: Consider caching generated images to reduce costs
4. **Error Handling**: Always handle generation failures gracefully

## Example Usage

```python
import requests

# Generate plating image
with open('food_image.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/generate-plating-image',
        files={'image': f},
        data={'text': 'elegant fine dining presentation with microgreens'}
    )

result = response.json()
print(f"Generated image: {result['image_url']}")
```

## Support

If you encounter issues:
1. Check the server logs
2. Verify AWS credentials and permissions
3. Test with the health endpoint
4. Review the troubleshooting section above