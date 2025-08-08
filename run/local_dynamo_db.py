#!/usr/bin/env python3
"""
DynamoDB Local Setup Script
Creates the required tables for the scraper portfolio application.
"""

import boto3
import os
import argparse
import json
from botocore.exceptions import ClientError
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_dynamodb_resource():
    endpoint_url = os.getenv('DYNAMODB_ENDPOINT', 'http://localhost:4566')
    session = boto3.session.Session(
        aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID', 'localkey'),
        aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY', 'localsecret'),
        region_name=os.getenv('AWS_REGION', 'eu-west-2')
    )
    return session.resource(
        'dynamodb',
        endpoint_url=endpoint_url
    )

def create_scraper_table(dynamodb, table_name):
    try:
        table = dynamodb.create_table(
            TableName=table_name,
            KeySchema=[
                {
                    'AttributeName': 'external_job_id',
                    'KeyType': 'HASH'  # Partition key
                },
                {
                    'AttributeName': 'scrape_type_batch_number',
                    'KeyType': 'RANGE'  # Sort key
                }
            ],
            AttributeDefinitions=[
                {
                    'AttributeName': 'external_job_id',
                    'AttributeType': 'S'
                },
                {
                    'AttributeName': 'scrape_type_batch_number',
                    'AttributeType': 'S'
                }
            ],
            BillingMode='PAY_PER_REQUEST'  # On-demand billing for local development
        )
        
        # Wait for table to be created
        print(f"Creating table {table_name}...")
        table.wait_until_exists()
        print(f"Table {table_name} created successfully!")
        
        return table
        
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceInUseException':
            print(f"Table {table_name} already exists.")
            return dynamodb.Table(table_name)
        else:
            print(f"Error creating table {table_name}: {e}")
            raise

def list_tables(dynamodb):
    """List all tables in DynamoDB Local."""
    try:
        client = dynamodb.meta.client
        response = client.list_tables()
        return response['TableNames']
    except ClientError as e:
        print(f"Error listing tables: {e}")
        return []
        
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceNotFoundException':
            print(f"Table '{table_name}' does not exist. Run with --setup to create it.")
        else:
            print(f"Error reading table data: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")

def setup_tables():
    """Set up DynamoDB tables in LocalStack."""
    print("Setting up DynamoDB tables in LocalStack...")
    
    # Get DynamoDB resource
    dynamodb = get_dynamodb_resource()
    
    # Get table name from environment
    table_name = os.getenv('DYNAMODB_TABLE_NAME', 'scraper')
    
    # List existing tables
    existing_tables = list_tables(dynamodb)
    print(f"Existing tables: {existing_tables}")
    
    # Create the scraper table
    table = create_scraper_table(dynamodb, table_name)
    
    # Verify table creation
    print(f"\nTable Details:")
    print(f"Table Name: {table.table_name}")
    print(f"Table Status: {table.table_status}")
    print(f"Item Count: {table.item_count}")
    
    print("\nDynamoDB setup in LocalStack completed successfully!")
    print(f"You can now use the '{table_name}' table for your scraper application.")
    print("LocalStack DynamoDB endpoint: http://localhost:4566")

def main():
    """Main function with command line argument support."""
    parser = argparse.ArgumentParser(
        description='DynamoDB management script for scraper portfolio (using LocalStack)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python local_dynamo_db.py --setup    # Create tables in LocalStack
  python local_dynamo_db.py --data     # Show table contents
  python local_dynamo_db.py --tables   # List all tables

Note: Requires LocalStack to be running with DynamoDB service enabled.
        """
    )
    
    parser.add_argument('--setup', action='store_true', 
                       help='Set up DynamoDB tables')
    parser.add_argument('--data', action='store_true',
                       help='Show contents of the scraper table')
    parser.add_argument('--tables', action='store_true',
                       help='List all tables in DynamoDB Local')
    
    args = parser.parse_args()
    
    # If no arguments provided, default to setup (backward compatibility)
    if not args.setup and not args.data and not args.tables:
        setup_tables()
        return
    
    if args.setup:
        setup_tables()
    
    if args.data:
        dynamodb = get_dynamodb_resource()
        table_name = os.getenv('DYNAMODB_TABLE_NAME', 'scraper')
        show_table_data(dynamodb, table_name)
    
    if args.tables:
        dynamodb = get_dynamodb_resource()
        tables = list_tables(dynamodb)
        if tables:
            print("Tables in DynamoDB Local:")
            for table in tables:
                print(f"  - {table}")
        else:
            print("No tables found in LocalStack DynamoDB")

if __name__ == "__main__":
    main()