#!/usr/bin/env python3

import argparse
import os
import sys
import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def check_localstack_connection():
    """Check if LocalStack is running and accessible"""
    print("Checking LocalStack connection...")
    
    try:
        # Try to connect to LocalStack S3 endpoint
        s3_client = boto3.client(
            's3',
            endpoint_url='http://localhost:4566',
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID', 'localkey'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY', 'localsecret'),
            region_name=os.getenv('AWS_REGION', 'eu-west-2')
        )
        
        # Test connection by listing buckets
        s3_client.list_buckets()
        print("✅ LocalStack S3 service is accessible")
        return True
        
    except Exception as e:
        print(f"❌ Cannot connect to LocalStack S3 service: {e}")
        print("Please ensure LocalStack is running with S3 service enabled:")
        print("  localstack start")
        return False

def setup_s3_bucket():
    """Create the S3 bucket for testing"""
    print("Setting up S3 bucket...")
    
    # Configure S3 client for LocalStack
    s3_client = boto3.client(
        's3',
        endpoint_url=os.getenv('S3_ENDPOINT_URL', 'http://localhost:4566'),
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID', 'localkey'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY', 'localsecret'),
        region_name=os.getenv('AWS_REGION', 'eu-west-2')
    )
    
    bucket_name = os.getenv('S3_BUCKET_NAME', 'scraper-content-local')
    
    try:
        # Check if bucket exists
        s3_client.head_bucket(Bucket=bucket_name)
        print(f"Bucket {bucket_name} already exists")
        
    except ClientError as e:
        error_code = int(e.response['Error']['Code'])
        if error_code == 404:
            # Create bucket
            try:
                s3_client.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={'LocationConstraint': 'eu-west-2'}
                )
                print(f"Created bucket: {bucket_name}")
                
            except ClientError as create_error:
                print(f"Failed to create bucket: {create_error}")
                return False
        else:
            print(f"Error checking bucket: {e}")
            return False
    
    # Test bucket access
    try:
        s3_client.put_object(
            Bucket=bucket_name,
            Key='test/test.txt',
            Body='Test content'
        )
        print("Successfully tested S3 write access")
        
        # Clean up test object
        s3_client.delete_object(Bucket=bucket_name, Key='test/test.txt')
        print("S3 setup completed successfully")
        return True
        
    except ClientError as e:
        print(f"Failed to test S3 access: {e}")
        return False

def list_bucket_contents():
    """List all objects in the S3 bucket"""
    try:
        s3_client = boto3.client(
            's3',
            endpoint_url=os.getenv('S3_ENDPOINT_URL', 'http://localhost:4566'),
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID', 'localkey'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY', 'localsecret'),
            region_name=os.getenv('AWS_REGION', 'eu-west-2')
        )
        
        bucket_name = os.getenv('S3_BUCKET_NAME', 'scraper-content-local')
        response = s3_client.list_objects_v2(Bucket=bucket_name)
        
        if 'Contents' not in response:
            print("No objects found in bucket")
            return
        
        print(f"Found {len(response['Contents'])} objects in bucket:")
        print("\n{:<60} {:>10} {}".format("Key", "Size (B)", "Last Modified"))
        print("-" * 90)
        
        for obj in response['Contents']:
            print("{:<60} {:>10} {}".format(
                obj['Key'][:60], 
                obj['Size'], 
                obj['LastModified'].strftime('%Y-%m-%d %H:%M:%S')
            ))
            
    except ClientError as e:
        print(f"Error listing bucket contents: {e}")
        return False
    except Exception as e:
        print(f"Error connecting to LocalStack: {e}")
        print("Make sure LocalStack is running: docker ps | grep localstack")
        return False

def view_file_content(key: str):
    """View the content of a specific S3 object"""
    try:
        s3_client = boto3.client(
            's3',
            endpoint_url=os.getenv('S3_ENDPOINT_URL', 'http://localhost:4566'),
            aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID', 'localkey'),
            aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY', 'localsecret'),
            region_name=os.getenv('AWS_REGION', 'eu-west-2')
        )
        
        bucket_name = os.getenv('S3_BUCKET_NAME', 'scraper-content-local')
        response = s3_client.get_object(Bucket=bucket_name, Key=key)
        content = response['Body'].read().decode('utf-8')
        
        print(f"\n📄 Content of: {key}")
        print(f"📊 Size: {len(content)} characters")
        print("=" * 80)
        print(content)
        print("=" * 80)
        
    except ClientError as e:
        if e.response['Error']['Code'] == 'NoSuchKey':
            print(f"❌ File not found: {key}")
        else:
            print(f"❌ Error retrieving file: {e}")
    except Exception as e:
        print(f"❌ Error connecting to LocalStack: {e}")
        print("Make sure LocalStack is running: localstack status")

def main():
    """Main function with command-line argument support"""
    parser = argparse.ArgumentParser(
        description='LocalStack S3 setup and management for scraper portfolio',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  python local_s3.py                    # Setup S3 bucket in LocalStack
  python local_s3.py --contents         # List all files in bucket
  python local_s3.py --view "key/path"   # View specific file content

Note: Requires LocalStack to be running with S3 service enabled."""
    )
    
    parser.add_argument('--contents', action='store_true', 
                       help='List all objects in the S3 bucket')
    parser.add_argument('--view', type=str, metavar='KEY',
                       help='View the content of a specific S3 object by key')
    
    args = parser.parse_args()
    
    # Handle different command options
    if args.contents:
        print("📋 Listing S3 bucket contents...")
        list_bucket_contents()
        return
    
    if args.view:
        print(f"👀 Viewing content of: {args.view}")
        view_file_content(args.view)
        return
    
    # Default behavior: setup S3 bucket in LocalStack
    print("Setting up S3 bucket in LocalStack for scraper portfolio...")
    
    if not check_localstack_connection():
        sys.exit(1)
    
    if not setup_s3_bucket():
        sys.exit(1)
    
    bucket_name = os.getenv('S3_BUCKET_NAME', 'scraper-content-local')
    endpoint_url = os.getenv('S3_ENDPOINT_URL', 'http://localhost:4566')
    
    print("\n✅ LocalStack S3 setup completed!")
    print(f"S3 endpoint: {endpoint_url}")
    print(f"Bucket: {bucket_name}")
    print("\nUseful commands:")
    print("  python local_s3.py --contents         # List all files")
    print("  python local_s3.py --view 'key/path'  # View file content")
    print("  localstack stop                       # Stop LocalStack")

if __name__ == "__main__":
    main()
