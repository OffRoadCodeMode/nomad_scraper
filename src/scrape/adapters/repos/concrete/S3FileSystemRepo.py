#lib
import boto3
import logging
import os
from typing import Optional
from botocore.exceptions import ClientError, NoCredentialsError

#domain
from scrape.adapters.repos.IFileSystemRepo import IFileSystemRepo

logger = logging.getLogger(__name__)

class S3FileSystemRepo(IFileSystemRepo):
    def __init__(self, bucket_name: str, aws_access_key_id: str = None, 
                 aws_secret_access_key: str = None, region_name: str = 'eu-west-2',
                 endpoint_url: str = None):
        self.bucket_name = bucket_name
        self.aws_access_key_id = aws_access_key_id
        self.aws_secret_access_key = aws_secret_access_key
        self.region_name = region_name
        self.endpoint_url = endpoint_url  # For LocalStack or other S3-compatible services
        self.s3_client = None
        
    def set_session(self):
        # Initialize S3 client
        try:
            env = os.getenv('ENVIRONMENT', os.getenv('PYTHON_ENV', 'production')).lower()
            if env in ['local']:
                # Local development with LocalStack
                endpoint_url = os.getenv('S3_ENDPOINT_URL', 'http://localhost:4566')
                self.s3_client = boto3.client(
                    's3',
                    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
                    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
                    region_name=os.getenv('AWS_REGION', 'eu-west-2'),
                    endpoint_url=endpoint_url
                )
            else:
                # Production AWS environment
                self.s3_client = boto3.client(
                    's3',
                    region_name=os.getenv('AWS_REGION', 'eu-west-2')
                )
            
            # Ensure bucket exists
            self._ensure_bucket_exists()
            
        except NoCredentialsError:
            logger.error("AWS credentials not found")
            raise
        except Exception as e:
            logger.error(f"Failed to initialize S3 client: {e}")
            raise
    
    def close_session(self):
        """Close S3 client connection"""
        if self.s3_client:
            self.s3_client.close()
            self.s3_client = None
    
    async def store_content(self, content: str, key: str) -> str:

        if not self.s3_client:
            raise RuntimeError("S3 client not initialized. Call set_session() first.")
        
        try:
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=content.encode('utf-8'),
                ContentType='text/markdown'
            )
            logger.info(f"Successfully stored content at s3://{self.bucket_name}/{key}")
            return f"s3://{self.bucket_name}/{key}"
            
        except ClientError as e:
            logger.error(f"Failed to store content in S3: {e}")
            raise
    
    async def retrieve_content(self, storage_path: str) -> Optional[str]:

        if not self.s3_client:
            raise RuntimeError("S3 client not initialized. Call set_session() first.")
        
        try:
            # Parse S3 path
            if not storage_path.startswith('s3://'):
                raise ValueError(f"Invalid S3 path format: {storage_path}")
            
            path_parts = storage_path[5:].split('/', 1)  # Remove 's3://' prefix
            if len(path_parts) != 2:
                raise ValueError(f"Invalid S3 path format: {storage_path}")
            
            bucket, key = path_parts
            
            response = self.s3_client.get_object(Bucket=bucket, Key=key)
            content = response['Body'].read().decode('utf-8')
            logger.info(f"Successfully retrieved content from {storage_path}")
            return content
            
        except ClientError as e:
            if e.response['Error']['Code'] == 'NoSuchKey':
                logger.warning(f"Content not found at {storage_path}")
                return None
            else:
                logger.error(f"Failed to retrieve content from S3: {e}")
                raise
    
    async def delete_content(self, storage_path: str) -> bool:

        if not self.s3_client:
            raise RuntimeError("S3 client not initialized. Call set_session() first.")
        
        try:
            # Parse S3 path
            if not storage_path.startswith('s3://'):
                raise ValueError(f"Invalid S3 path format: {storage_path}")
            
            path_parts = storage_path[5:].split('/', 1)  # Remove 's3://' prefix
            if len(path_parts) != 2:
                raise ValueError(f"Invalid S3 path format: {storage_path}")
            
            bucket, key = path_parts
            
            self.s3_client.delete_object(Bucket=bucket, Key=key)
            logger.info(f"Successfully deleted content at {storage_path}")
            return True
            
        except ClientError as e:
            logger.error(f"Failed to delete content from S3: {e}")
            return False
    
    def _ensure_bucket_exists(self):
        try:
            self.s3_client.head_bucket(Bucket=self.bucket_name)
        except ClientError as e:
            error_code = int(e.response['Error']['Code'])
            if error_code == 404:
                # Bucket doesn't exist, create it
                try:
                    if self.region_name == 'us-east-1':
                        # us-east-1 doesn't need LocationConstraint
                        self.s3_client.create_bucket(Bucket=self.bucket_name)
                    else:
                        self.s3_client.create_bucket(
                            Bucket=self.bucket_name,
                            CreateBucketConfiguration={'LocationConstraint': self.region_name}
                        )
                    logger.info(f"Created S3 bucket: {self.bucket_name}")
                except ClientError as create_error:
                    logger.error(f"Failed to create S3 bucket: {create_error}")
                    raise
            else:
                logger.error(f"Failed to access S3 bucket: {e}")
                raise
