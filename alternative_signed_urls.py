"""
Alternative approach using signed URLs instead of public bucket access
This is more secure but requires generating temporary URLs
"""

import boto3
from botocore.exceptions import ClientError
import logging

logger = logging.getLogger(__name__)

def upload_to_s3_with_signed_url(file_content: bytes, file_name: str, content_type: str, expiration: int = 3600) -> str:
    """
    Upload file to S3 and return a signed URL (more secure alternative).
    
    Args:
        file_content: The file content as bytes
        file_name: Name of the file to store
        content_type: MIME type of the file
        expiration: URL expiration time in seconds (default: 1 hour)
    
    Returns:
        Signed URL that expires after the specified time
    """
    if not S3_BUCKET_NAME or S3_BUCKET_NAME == "your-bucket-name":
        logger.warning("S3 bucket not configured, skipping upload")
        return None
        
    try:
        # Upload the file (no ACL needed)
        s3_client.put_object(
            Bucket=S3_BUCKET_NAME,
            Key=file_name,
            Body=file_content,
            ContentType=content_type
        )
        
        # Generate signed URL
        signed_url = s3_client.generate_presigned_url(
            'get_object',
            Params={'Bucket': S3_BUCKET_NAME, 'Key': file_name},
            ExpiresIn=expiration
        )
        
        logger.info(f"Generated signed URL for {file_name}, expires in {expiration} seconds")
        return signed_url
        
    except ClientError as e:
        logger.error(f"Failed to upload to S3 or generate signed URL: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return None

# If you want to use this approach, replace the upload_to_s3 function in main.py with:
"""
def upload_to_s3(file_content: bytes, file_name: str, content_type: str) -> str:
    # Use signed URLs with 24 hour expiration for generated images
    return upload_to_s3_with_signed_url(file_content, file_name, content_type, expiration=86400)
"""