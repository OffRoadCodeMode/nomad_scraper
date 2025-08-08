#lib
import logging
from typing import List

#domain
from scrape.service_layer.units_of_work.IFileSystemUnitOfWork import IFileSystemUnitOfWork
from scrape.adapters.repos.IFileSystemRepo import IFileSystemRepo

logger = logging.getLogger(__name__)

class S3FileSystemUnitOfWork(IFileSystemUnitOfWork):
    """S3-based file system unit of work implementation"""
    
    def __init__(self, file_storage_repo: IFileSystemRepo):
        self._file_storage = file_storage_repo
        self._operations: List[dict] = []  # Track operations for rollback
    
    @property
    def file_storage(self) -> IFileSystemRepo:
        return self._file_storage
    
    @file_storage.setter
    def file_storage(self, repo: IFileSystemRepo) -> None:
        self._file_storage = repo
    
    def __enter__(self):
        self._operations = []  # Reset operations tracking
        return super().__enter__()
    
    def _commit(self):
        """
        For S3, operations are immediately persisted, so commit is a no-op.
        In a more complex scenario, we might batch operations here.
        """
        logger.info(f"Committed {len(self._operations)} file system operations")
        self._operations = []
    
    def _rollback(self):
        """
        Attempt to rollback file system operations.
        For S3, this means deleting any files that were created during this transaction.
        """
        logger.warning(f"Rolling back {len(self._operations)} file system operations")
        
        # Rollback operations in reverse order
        for operation in reversed(self._operations):
            try:
                if operation['type'] == 'store':
                    # Delete the stored file
                    storage_path = operation['storage_path']
                    logger.info(f"Rolling back store operation: deleting {storage_path}")
                    # Note: We can't use await here since __exit__ is not async
                    # In a production system, you might want to queue these for async cleanup
                    # For now, we'll log the rollback attempt
                    logger.warning(f"Rollback needed for {storage_path} - manual cleanup may be required")
                    
            except Exception as e:
                logger.error(f"Failed to rollback operation {operation}: {e}")
        
        self._operations = []
    
    def track_store_operation(self, storage_path: str):
        """Track a store operation for potential rollback"""
        self._operations.append({
            'type': 'store',
            'storage_path': storage_path
        })
