#lib
from pydantic import BaseModel
from typing import List, Literal, Any, Dict
import boto3
import os
import uuid
from datetime import datetime, timezone
from dataclasses import asdict, is_dataclass

#domain
from scrape.adapters.repos.IRepo import IRepo
from scrape.domain.models.scrape import IScrape

#DynamoDB batch-based storage schema
#Each batch is stored as separate metadata and results items using dynamic sortKey

#All DynamoDB items share these fields - unified schema with data field
class DynamoDBBaseItem(BaseModel):
    external_job_id: str
    timestamp: str
    batch_number: int
    sort_key_value: str
    data: Any  # Contains either metadata dict or results list

class DynamoDBRepository(IRepo):
    def __init__(self):
        super().__init__()
        
    #Concrete implementation of IRepo _add for dynamodb    
    def _add(self, scrape : IScrape):
        try:
            self._store_metadata_item(scrape)
            if scrape.scrapeResults:
                self._store_results_items(scrape)
        except Exception as e:
            print(f"Error storing scrape {scrape.external_job_id}: {e}")
            raise
        
    def _update(self, scrape : IScrape):
        try:
            print("Updating scrape results for", scrape.external_job_id)
            if scrape.scrapeResults:
                self._store_results_items(scrape)
        except Exception as e:
            print(f"Error updating scrape results for {scrape.external_job_id}: {e}")
            raise

    
    def _get(self, external_job_id : str, batch_number: int = None) -> IScrape:
        try:
            batch_items = self._get_batch_items(external_job_id, batch_number)
            metadata_item = batch_items['metadata']
            if not metadata_item:
                return None
            scrape = self._reconstruct_scrape_from_metadata(metadata_item)
            if batch_items['results']:
                self._attach_results_to_scrape(scrape, batch_items['results'])
            return scrape
        except Exception as e:
            print(f"Error retrieving scrape {external_job_id}, batch {batch_number}: {e}")
            return None

    #Store batch metadata item in dynamodb using dynamic sortKey
    def _store_metadata_item(self, scrape : IScrape):
        metadata_payload = self._serialize_for_dynamodb(scrape.scrapeRequest)
        sort_key_value = self._build_sort_key_value(scrape.scrapeRequest)
        
        metadata_item = {
            'external_job_id': scrape.external_job_id,
            scrape.scrapeRequest.sortKey.name: "METADATA_" + sort_key_value,
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'batch_number': scrape.scrapeRequest.batchNumber,
            'data': metadata_payload
        }
        
        self.table.put_item(Item=metadata_item)

    #Store batch results item in dynamodb using dynamic sortKey
    def _store_results_items(self, scrape : IScrape):    
        if not scrape.scrapeResults or not scrape.scrapeResults.results:
            return
            
        serialized_results = self._serialize_for_dynamodb(scrape.scrapeResults.results)
        sort_key_value = self._build_sort_key_value(scrape.scrapeRequest)
        
        results_item = {
            'external_job_id': scrape.external_job_id,
            scrape.scrapeRequest.sortKey.name: "RESULT_" + sort_key_value,
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'batch_number': scrape.scrapeRequest.batchNumber,
            'data': serialized_results
        }
        
        self.table.put_item(Item=results_item)
    
    #Build dynamic sort key value from ScrapeRequest using dot notation
    def _build_sort_key_value(self, scrape_request) -> str:
        sort_key_template = scrape_request.sortKey.value
        
        # Handle concatenation with + operator
        if '+' in sort_key_template:
            parts = sort_key_template.split('+')
            values = []
            for part in parts:
                part = part.strip()
                value = self._resolve_dot_notation_path(part, scrape_request)
                values.append(str(value) if value is not None else '')
            return '#'.join(values)
        else:
            # Single dot notation path
            value = self._resolve_dot_notation_path(sort_key_template, scrape_request)
            return str(value) if value is not None else ''
    
    #Resolve dot notation path dynamically in ScrapeRequest payload
    def _resolve_dot_notation_path(self, path: str, scrape_request) -> any:
        # Convert ScrapeRequest to dict for dynamic traversal
        payload = scrape_request.to_serializable_dict()
        
        # Split path by dots and traverse
        path_parts = path.split('.')
        current = payload
        
        for part in path_parts:
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return None
        
        return current
            
    #Serialize object for dynamodb
    def _serialize_for_dynamodb(self, obj : Any):
        if is_dataclass(obj):
            return asdict(obj)
        elif isinstance(obj, list):
            return [self._serialize_for_dynamodb(item) for item in obj]
        elif isinstance(obj, dict):
            return {key: self._serialize_for_dynamodb(value) for key, value in obj.items()}
        elif hasattr(obj, 'to_serializable_dict'):
            return obj.to_serializable_dict()
        elif hasattr(obj, 'model_dump'):
            return obj.model_dump()
        else:
            return obj

    #Get batch items (metadata and results) for a specific batch from dynamodb
    def _get_batch_items(self, external_job_id: str, batch_number: int = None) -> dict:
        response = self.table.query(
            KeyConditionExpression='external_job_id = :eid',
            ExpressionAttributeValues={
                ':eid': external_job_id
            }
        )
        
        items = response.get('Items', [])
        if not items:
            return {'metadata': None, 'results': None}
        
        metadata_item = None
        results_item = None
        
        for item in items:
            item_batch_number = item.get('batch_number')
            
            # If batch_number is specified, filter by it
            if batch_number is not None and item_batch_number != batch_number:
                continue
            
            # Distinguish metadata vs results by checking sort key prefix
            sort_key_field = None
            for key in item.keys():
                if key != 'external_job_id' and key != 'timestamp' and key != 'batch_number' and key != 'data':
                    sort_key_field = key
                    break
            
            if sort_key_field and item[sort_key_field].startswith('METADATA_'):
                metadata_item = item
            elif sort_key_field and item[sort_key_field].startswith('RESULT_'):
                results_item = item
        
        return {'metadata': metadata_item, 'results': results_item}

    #Reconstruct scrape from metadata item
    def _reconstruct_scrape_from_metadata(self, metadata_item: dict):
        metadata_payload = metadata_item['data']
        from scrape.domain.objects.scrapeRequest import ScrapeRequest
        scrape_request = ScrapeRequest(**metadata_payload)
        from scrape.domain.models.scrape import Scrape
        return Scrape(scrape_request)

    #Attach results to scrape
    def _attach_results_to_scrape(self, scrape : IScrape, results_item: dict):
        if results_item:
            scrape_results = self._reconstruct_scrape_results(results_item)
            scrape.storeResults(scrape_results)

    #Reconstruct scrape results from batch results item
    def _reconstruct_scrape_results(self, results_item: dict):
        from scrape.domain.objects.scrapeResults import ScrapeResults
        results_data = results_item.get('data', {})
        return ScrapeResults(results_data)
    
    def set_db_session(self):
        try:
            table_name = os.environ.get('DYNAMODB_TABLE_NAME')
            if not table_name:
                raise ValueError('DYNAMODB_TABLE_NAME environment variable not set')
            self.db = self._get_dynamodb()
            self.table = self.db.Table(table_name)
        except Exception as e:
            print(f"Error setting up DynamoDB session: {e}")
            raise
        
    def _get_dynamodb(self):
        env = os.getenv('ENVIRONMENT', os.getenv('PYTHON_ENV', 'production')).lower()
        if env in ['local']:
            endpoint_url = os.getenv('DYNAMODB_ENDPOINT', 'http://localhost:8000')
            session = boto3.session.Session(
                aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
                aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
                region_name=os.getenv('AWS_REGION', 'eu-west-2')
            )
            return session.resource(
                'dynamodb',
                endpoint_url=endpoint_url
            )
        else:
            return boto3.resource('dynamodb', region_name=os.getenv('AWS_REGION', 'eu-west-2'))
            
    def close_db_session(self):
        self.db = None
        self.table = None
