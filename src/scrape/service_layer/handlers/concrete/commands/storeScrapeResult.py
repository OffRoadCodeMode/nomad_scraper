#lib
import uuid
from dataclasses import dataclass, replace
from typing import List

#domain
from scrape.service_layer.handlers.IHandler import IHandler
from scrape.domain.commands.concrete.storeScrapeResult import StoreScrapeResultCommand
from scrape.service_layer.units_of_work.IUnitOfWork import IUnitOfWork
from scrape.service_layer.units_of_work.IFileSystemUnitOfWork import IFileSystemUnitOfWork
from scrape.domain.objects.scrapeResults import ScrapeResults
from scrape.domain.objects.urlResult import UrlResult

@dataclass
class StoreScrapeResultHandler(IHandler):
    async def handle(self, message: StoreScrapeResultCommand, nosql_uow: IUnitOfWork, 
                    fs_uow: IFileSystemUnitOfWork):
        
        # First, store content in S3 and get updated results with storage paths
        with fs_uow:
            updated_results = await self._store_content_and_update_results(
                results=message.scrapeResults.results,
                job_id=message.external_job_id,
                fs_uow=fs_uow
            )
            fs_uow.commit()
        
        # Create updated scrape results with storage paths instead of content
        updated_scrape_results = ScrapeResults(updated_results)
        updated_scrape_results.timestamp = message.scrapeResults.timestamp
        
        # Then store metadata in DynamoDB
        with nosql_uow:
            scrape = nosql_uow.scrapes.get(external_job_id=message.external_job_id)
            if scrape is None:
                raise Exception("Scrape not found")
            scrape.storeResults(updated_scrape_results)
            nosql_uow.scrapes.update(scrape)
            nosql_uow.commit()
            return nosql_uow.collect_new_events()
    
    async def _store_content_and_update_results(self, results: List[UrlResult], job_id: str, 
                                               fs_uow: IFileSystemUnitOfWork) -> List[UrlResult]:
        # Store content for each result in S3 and update results with storage paths
        updated_results = []
        
        for i, result in enumerate(results):
            if result.content and result.success:
                # Generate unique storage key
                storage_key = self._generate_storage_key(job_id, result.url, i)
                
                # Store content in S3
                storage_path = await fs_uow.file_storage.store_content(
                    content=result.content,
                    key=storage_key
                )
                
                # Track operation for rollback
                if hasattr(fs_uow, 'track_store_operation'):
                    fs_uow.track_store_operation(storage_path)
                
                # Create updated result with storage_path and without content
                updated_result = replace(
                    result,
                    storage_path=storage_path,
                    content=None  # Remove content from metadata
                )
                updated_results.append(updated_result)
            else:
                # Keep result as-is if no content or failed scrape
                updated_results.append(result)
        
        return updated_results
    
    def _generate_storage_key(self, job_id: str, url: str, index: int) -> str:
        # Generate a unique storage key for the content
        # Create a safe filename from URL
        safe_url = url.replace('://', '_').replace('/', '_').replace('?', '_').replace('&', '_')
        
        # Truncate if too long
        if len(safe_url) > 100:
            safe_url = safe_url[:100]
        
        # Generate unique identifier
        unique_id = str(uuid.uuid4())[:8]
        
        # Create storage key: job_id/index_safe_url_unique_id.md
        storage_key = f"scrapes/{job_id}/{index:03d}_{safe_url}_{unique_id}.md"
        return storage_key