#!/usr/bin/env python3
"""
Setup script for Nova services integration.
"""

import os
import sys
import subprocess
import boto3
from botocore.exceptions import ClientError

def install_requirements():
    """Install required packages."""
    print("📦 Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements_nova.txt"])
        print("✅ Packages installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install packages: {e}")
        return False
    return True

def check_aws_credentials():
    """Check if AWS credentials are configured."""
    print("🔐 Checking AWS credentials...")
    try:
        session = boto3.Session()
        credentials = session.get_credentials()
        if credentials is None:
            print("❌ AWS credentials not found")
            print("Please configure your AWS credentials using:")
            print("  - AWS CLI: aws configure")
            print("  - Environment variables: AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY")
            print("  - IAM roles (if running on EC2)")
            return False
        
        # Test credentials by listing S3 buckets
        s3 = boto3.client('s3')
        s3.list_buckets()
        print("✅ AWS credentials are valid")
        return True
        
    except ClientError as e:
        print(f"❌ AWS credentials test failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error checking AWS credentials: {e}")
        return False

def check_bedrock_access():
    """Check if Bedrock service is accessible."""
    print("🧠 Checking Bedrock access...")
    try:
        bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')
        # Try to list foundation models to test access
        bedrock.list_foundation_models()
        print("✅ Bedrock access confirmed")
        return True
    except ClientError as e:
        print(f"❌ Bedrock access failed: {e}")
        print("Please ensure you have proper permissions for Amazon Bedrock")
        return False
    except Exception as e:
        print(f"❌ Unexpected error checking Bedrock: {e}")
        return False

def create_s3_bucket(bucket_name):
    """Create S3 bucket if it doesn't exist."""
    print(f"🪣 Checking S3 bucket: {bucket_name}")
    try:
        s3 = boto3.client('s3')
        
        # Check if bucket exists
        try:
            s3.head_bucket(Bucket=bucket_name)
            print(f"✅ S3 bucket '{bucket_name}' already exists")
            return True
        except ClientError as e:
            if e.response['Error']['Code'] == '404':
                # Bucket doesn't exist, create it
                print(f"📦 Creating S3 bucket: {bucket_name}")
                s3.create_bucket(Bucket=bucket_name)
                
                # Set bucket policy for public read access to uploaded files
                bucket_policy = {
                    "Version": "2012-10-17",
                    "Statement": [
                        {
                            "Sid": "PublicReadGetObject",
                            "Effect": "Allow",
                            "Principal": "*",
                            "Action": "s3:GetObject",
                            "Resource": f"arn:aws:s3:::{bucket_name}/*"
                        }
                    ]
                }
                
                s3.put_bucket_policy(
                    Bucket=bucket_name,
                    Policy=str(bucket_policy).replace("'", '"')
                )
                
                print(f"✅ S3 bucket '{bucket_name}' created successfully")
                return True
            else:
                raise e
                
    except ClientError as e:
        print(f"❌ S3 bucket operation failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error with S3 bucket: {e}")
        return False

def main():
    """Main setup function."""
    print("🚀 Setting up Nova services integration...")
    print("=" * 50)
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("⚠️  No .env file found. Please copy .env.nova.example to .env and configure it.")
        return False
    
    success = True
    
    # Install requirements
    if not install_requirements():
        success = False
    
    # Check AWS credentials
    if not check_aws_credentials():
        success = False
    
    # Check Bedrock access
    if not check_bedrock_access():
        success = False
    
    # Create S3 bucket if specified
    bucket_name = os.getenv('S3_BUCKET_NAME')
    if bucket_name and bucket_name != 'your-bucket-name-here':
        if not create_s3_bucket(bucket_name):
            success = False
    else:
        print("⚠️  S3_BUCKET_NAME not configured in .env file")
        success = False
    
    print("=" * 50)
    if success:
        print("✅ Setup completed successfully!")
        print("You can now run the server with: python main.py")
    else:
        print("❌ Setup completed with errors. Please fix the issues above.")
    
    return success

if __name__ == "__main__":
    main()