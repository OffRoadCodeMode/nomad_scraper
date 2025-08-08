import pytest
import boto3
from moto import mock_aws
from scrape.service_layer.units_of_work.concrete.S3FileSystemUnitOfWork import S3FileSystemUnitOfWork
from scrape.adapters.repos.concrete.S3FileSystemRepo import S3FileSystemRepo


@mock_aws
class TestS3FileSystemUnitOfWorkIntegration:
    def setup_method(self, method):
        # Setup mock S3
        self.s3_client = boto3.client('s3', region_name='us-east-1')
        self.bucket_name = 'test-fs-bucket'
        
        # Create test bucket
        self.s3_client.create_bucket(Bucket=self.bucket_name)
        
        # Initialize repository and unit of work
        self.repo = S3FileSystemRepo(
            bucket_name=self.bucket_name,
            aws_access_key_id='test_key',
            aws_secret_access_key='test_secret',
            region_name='us-east-1'
        )
        self.repo.s3_client = self.s3_client
        
        self.uow = S3FileSystemUnitOfWork(self.repo)
        
    def test_unit_of_work_initialization(self):
        # Test that unit of work initializes correctly
        assert self.uow is not None
        assert self.uow.file_storage is not None
        assert self.uow.file_storage == self.repo
        
    def test_context_manager_basic_functionality(self):
        # Test basic context manager functionality
        with self.uow:
            assert self.uow.file_storage is not None
            assert hasattr(self.uow, '_operations')
            
    def test_unit_of_work_has_required_interface(self):
        # Test that unit of work has the expected interface
        assert hasattr(self.uow, 'file_storage')
        assert hasattr(self.uow, 'commit')
        assert hasattr(self.uow, '__enter__')
        assert hasattr(self.uow, '__exit__')
        assert callable(getattr(self.uow, 'commit'))
        
    def test_file_storage_property_access(self):
        # Test that file storage property is accessible
        with self.uow:
            assert hasattr(self.uow, 'file_storage')
            assert self.uow.file_storage is not None
            assert hasattr(self.uow.file_storage, 'store_content')
            assert hasattr(self.uow.file_storage, 'retrieve_content')
