# Nomad Scraper

A sophisticated domain-driven web scraping application built with Domain-Driven Design (DDD) principles, featuring a command/event architecture with pluggable scraper and storage implementations. Comes ready packed with cloud native setup via AWS CDK.

## Overview

This project demonstrates a production-ready scraping system that separates business logic from infrastructure concerns through clean architecture patterns. The system is designed to be extensible, allowing contributors to implement new scrapers and storage mechanisms through well-defined interfaces.

Scrape metadata is stored in DynamoDB and the content is stored in S3. Scrapes are triggered from SQS (Or via a local API).

## Architecture

### Domain-Driven Design Principles

The application follows DDD architecture with clear separation of concerns:

- **Domain Layer**: Contains business entities, commands, events, and domain logic
- **Service Layer**: Handles command/event processing through message bus pattern
- **Adapter Layer**: Provides concrete implementations of domain interfaces
- **Entry Points**: API and Lambda handlers for different deployment scenarios

### Key Architectural Features

- **Interface-Based Design**: All components implement interfaces (prefixed with `I`)
- **Command/Event Pattern**: User actions are commands, business events drive workflows
- **Internal Message Bus**: Sequential processing of commands and events with internal queue
- **Unit of Work Pattern**: Transaction management across repositories
- **Repository Pattern**: Abstract data access with concrete implementations
- **Dependency Injection**: Custom DI system for loose coupling

### Current Implementations

#### Scrapers

**Crawl4AiScraper** (`src/scrape/adapters/scrapers/concrete/Crawl4Ai/`)
- Built on [Crawl4AI](https://crawl4ai.com/mkdocs/) - a powerful web crawling and data extraction library
- Features BM25-based content filtering for relevant content extraction
- Supports dynamic metadata-driven configuration
- Playwright-based rendering for JavaScript-heavy sites
- **Extended Capabilities Available**: Crawl4AI offers extensive functionality including:
  - Custom extraction strategies (CSS selectors, XPath, LLM-based)
  - Screenshot capture and PDF generation
  - Session management and cookie handling
  - Proxy support and rate limiting
  - Custom user agents and headers
  - Content chunking and summarization
  - Multi-format output (JSON, XML, Markdown)
  - See [Crawl4AI Documentation](https://crawl4ai.com/mkdocs/) for complete feature set

**IScraper Interface** (`src/scrape/adapters/scrapers/IScraper.py`)
- Abstract interface for implementing custom scrapers
- Enables pluggable scraper architectures
- Standardized async `doScrape()` method signature

#### Storage Systems

**DynamoDB Repository** (`src/scrape/adapters/repos/concrete/dynamoDBRepository.py`)
- NoSQL storage for scrape metadata and job tracking
- Supports dynamic sort key configuration
- Batch-based storage with configurable retention
- Optimized for high-throughput scraping operations

**S3 File System Repository** (`src/scrape/adapters/repos/concrete/S3FileSystemRepo.py`)
- Content storage with lifecycle management
- LocalStack support for local development
- Automatic content compression and organization
- Configurable bucket policies and retention rules

**Repository Interfaces**
- **IRepo**: Abstract repository pattern for metadata storage
- **IFileSystemRepo**: Abstract interface for content storage systems
- **IUnitOfWork**: Transaction management across repositories
- Enable custom storage implementations (PostgreSQL, MongoDB, etc.)

## Project Structure

```
src/scrape/
├── entrypoints/           # Application entry points
│   ├── api.py            # FastAPI REST API
│   └── lambda.py         # AWS Lambda handler
├── domain/               # Business logic and entities
│   ├── objects/          # Domain entities (ScrapeRequest, UrlResult, etc.)
│   ├── commands/         # User intentions (AddScrape, DoScrape, etc.)
│   └── events/           # Business events (ScrapeAdded, Scraped, etc.)
├── service_layer/        # Command/event handlers and message bus
│   ├── handlers/         # Command and event processors
│   └── messagebus.py     # Message routing and processing
└── adapters/             # Infrastructure implementations
    ├── scrapers/         # Scraper implementations
    └── repos/            # Repository implementations

cdk/                      # AWS CDK infrastructure
├── scraper/              # Application stacks
│   ├── lambda/           # Lambda function configuration
│   ├── dynamodb/         # DynamoDB table setup
│   ├── s3/               # S3 bucket configuration
│   ├── sqs/              # SQS queue setup
│   └── pipeline/         # CI/CD pipeline
└── run/                  # Deployment scripts
```

## Getting Started

### Prerequisites

- Python 3.9+
- Node.js 18+ (for CDK)
- AWS CLI configured
- LocalStack (for local development)

### Local Development Setup

1. **Clone and Setup Environment**
   ```bash
   git clone <repository-url>
   cd nomad_scraper
   cp .env.example .env
   # Edit .env with your configuration
   ```

2. **Install Dependencies**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Start LocalStack**
   ```bash
   pip install localstack
   localstack start
   ```

4. **Run Local Setup**
   ```bash
   ./run/run_local.sh
   ```

This script will:
- Install Python dependencies and Playwright
- Verify LocalStack is running
- Create DynamoDB tables
- Set up S3 buckets
- Start the FastAPI development server

### API Usage

The application exposes a REST API for submitting scrape requests for local testing (or for proxying with API Gateway).
The API is available at http://localhost:8000.

```bash
POST /scrape
Content-Type: application/json

{
  "external_job_id": "job-123",
  "urls": ["https://example.com", "https://example.org"],
  "batchNumber": 1,
  "sortKey": {
        "name": "scrape_type_batch_number",
        "value": "metaData.searchType+batchNumber"
  },
  "enableBM25Filter": true,
  "filterKeywordsPath": "metadata.keywords",
  "metadata": {
    "searchType": "news",
    "keywords": ["technology", "AI"]
  }
}
```

### BM25 Content Filtering

The scraper includes sophisticated content filtering using BM25 (Best Matching 25) algorithm for relevance-based content extraction (provided by Crawl4AI):

#### How BM25 Filtering Works
- **Algorithm**: Uses BM25 ranking function to score content relevance against filter keywords
- **Dynamic Configuration**: Controlled via `enableBM25Filter` and `filterKeywordsPath` parameters
- **Keyword Extraction**: Supports nested metadata paths for flexible keyword specification
- **Content Scoring**: Ranks scraped content sections by relevance to specified keywords
- **Threshold Filtering**: Only content above relevance threshold is retained

#### Configuration Parameters

**enableBM25Filter** (boolean)
- `true`: Activates BM25 content filtering
- `false`: Returns all scraped content without filtering

**filterKeywordsPath** (string)
- JSONPath-style string pointing to keywords in metadata
- Examples:
  - `"metadata.keywords"` - Direct keyword array
  - `"metadata.search.terms"` - Nested path
  - `"metadata.filters.content"` - Complex nested structure

**metadata** (object)
- Contains dynamic configuration including filter keywords
- Supports arbitrary nesting and data types
- Keywords can be:
  - String array: `["technology", "AI", "machine learning"]`
  - Single string: `"technology news"`
  - Complex objects with additional filtering criteria

#### Example Configurations

**Simple Keyword Filtering**
```json
{
  "enableBM25Filter": true,
  "filterKeywordsPath": "metadata.keywords",
  "metadata": {
    "keywords": ["python", "programming", "tutorial"]
  }
}
```

**Nested Metadata Structure**
```json
{
  "enableBM25Filter": true,
  "filterKeywordsPath": "metadata.search.terms",
  "metadata": {
    "search": {
      "terms": ["web scraping", "data extraction"],
      "category": "technical"
    }
  }
}
```

**Disabled Filtering**
```json
{
  "enableBM25Filter": false,
  "filterKeywordsPath": "",
  "metadata": {}
}
```

## AWS Deployment

The application can be deployed to AWS using the CDK setup. The cloud setup expects the scraper to be triggered from SQS. You can easily modify the code to use API Gateway, Step Functions or any other trigger you desire.

### Infrastructure Components

The CDK setup creates a complete AWS infrastructure:

- **Lambda Function**: Serverless execution environment
- **DynamoDB Table**: Metadata and job tracking storage
- **S3 Bucket**: Content storage with lifecycle policies
- **SQS Queue**: Message queuing with dead letter queue
- **ECR Repository**: Container image storage
- **CodeBuild Pipeline**: CI/CD automation

### Deployment Process

1. **Configure Environment**
   ```bash
   cd cdk
   cp .env.example .env
   # Configure AWS settings and secrets
   ```

2. **Deploy Infrastructure**
   ```bash
   ./cdk/run/deploy.sh dev  # or staging/production
   ```

The deployment script handles:
- AWS secrets creation
- CDK bootstrapping
- ECR repository setup
- Initial container build
- Complete stack deployment

3. **Destroy Infrastructure**
   ```bash
   ./cdk/run/destroy.sh dev
   ```

### Testing Deployed Infrastructure

After deployment, you can test the scraper by sending messages to the SQS queue:

1. **Find Your Queue Name**
   ```bash
   aws sqs list-queues --region eu-west-2 | grep scraper-queue-dev
   ```

2. **Send Test Message**
   ```bash
   aws sqs send-message \
     --queue-url https://sqs.eu-west-2.amazonaws.com/YOUR-ACCOUNT/scraper-queue-dev \
     --message-body '{
       "external_job_id": "test-job-123",
       "urls": ["https://example.com", "https://httpbin.org/html"],
       "batchNumber": 1,
       "sortKey": {
        "name": "scrape_type_batch_number",
        "value": "metaData.searchType+batchNumber"
       },
       "enableBM25Filter": true,
       "filterKeywordsPath": "metadata.keywords",
       "metadata": {
         "searchType": "test",
         "keywords": ["example", "test", "html"]
       }
     }' \
     --region eu-west-2
   ```

3. **Monitor Execution**
   ```bash
   # Check Lambda logs
   aws logs tail /aws/lambda/scraper-lambda-dev --follow --region eu-west-2
   
   # Check DynamoDB for results
   aws dynamodb scan --table-name scraper-dev --region eu-west-2
   
   # Check S3 for content files
   aws s3 ls s3://scraper-content-dev/scrapes/ --recursive
   ```

### Environment Configuration

The system supports multiple environments (dev, staging, production) with:
- Environment-specific resource naming
- Configurable retention policies
- Separate AWS accounts/regions
- Environment-specific secrets management

## Testing

The project includes comprehensive test coverage:

```bash
# Run all tests
pytest

# Run specific test categories
pytest tests/unit/          # Unit tests
pytest tests/integration/   # Integration tests
pytest tests/e2e/          # End-to-end tests
```

Test architecture includes:
- **Unit Tests**: Domain logic and service layer testing
- **Integration Tests**: Repository and adapter testing
- **End-to-End Tests**: Full application workflow testing
- **Factory Pattern**: Consistent test data creation

## Contributing

### Adding New Scrapers

1. Implement the `IScraper` interface:
   ```python
   from scrape.adapters.scrapers.IScraper import IScraper
   
   class CustomScraper(IScraper):
       async def doScrape(self, scrape_request: ScrapeRequest) -> ScrapeResults:
           # Implementation here
   ```

2. Register in `bootstrap.py`:
   ```python
   def inject_dependencies() -> MessageBus:
       scraper = CustomScraper()
       # ... rest of configuration
   ```

### Adding New Storage Systems

1. Implement repository interfaces:
   ```python
   from scrape.adapters.repos.IRepo import IRepo
   
   class CustomRepository(IRepo):
       # Implement abstract methods
   ```

2. Implement unit of work pattern:
   ```python
   from scrape.service_layer.unit_of_work.IUnitOfWork import IUnitOfWork
   
   class CustomUnitOfWork(IUnitOfWork):
       # Implement transaction management
   ```

## Configuration

### Environment Variables

Key configuration options in `.env`:

```bash
# Environment
ENVIRONMENT=local|dev|staging|production

# AWS Configuration
AWS_REGION=eu-west-2

# DynamoDB
DYNAMODB_TABLE_NAME=scraper
DYNAMODB_ENDPOINT=http://localhost:4566  # LocalStack

# S3
S3_BUCKET_NAME=scraper-content
S3_ENDPOINT_URL=http://localhost:4566    # LocalStack
```

### AWS Secrets

Production deployments use AWS Secrets Manager for sensitive configuration:
- Database connection strings
- API keys
- Service credentials

## Monitoring and Observability

The application includes:
- **CloudWatch Logs**: Centralized logging
- **CloudWatch Metrics**: Performance monitoring
- **Dead Letter Queues**: Failed message handling
- **Structured Logging**: JSON-formatted application logs

## Performance Considerations

- **Batch Processing**: URLs processed in configurable batches
- **Concurrency Limits**: SQS concurrency controls prevent resource exhaustion
- **Content Storage**: Large content stored in S3, metadata in DynamoDB
- **Lifecycle Management**: Automated cleanup of old data

## Security

- **IAM Roles**: Least privilege access patterns
- **VPC Integration**: Network isolation options
- **Encryption**: At-rest and in-transit encryption
- **Secrets Management**: AWS Secrets Manager integration

## License

This project is licensed under the MIT License. See LICENSE file for details.

## Future Functionality & Contributions

This project is designed for extensibility and welcomes contributions in several key areas:

### Planned Enhancements

**Scraper Implementations**
- Additional scrapers: BeautifulSoup, Selenium, Scrapy integration
- Smart scraping: Adaptive fallback from lightweight to headless browser based on JavaScript detection
- Enhanced features: Proxy management, header customization, session persistence, rate limiting

**Storage Options**
- New repositories: PostgreSQL, MongoDB, Elasticsearch, Redis, local file system
- Advanced features: Data versioning, compression, backup integration, lifecycle management

**Infrastructure & Deployment**
- CDK triggers: API Gateway, Step Functions, EventBridge, CloudWatch Events, SNS, Kinesis
- Deployment: Multi-region support, auto-scaling, monitoring dashboards, cost optimization

**Advanced Capabilities**
- Content processing: LLM integration, image OCR, ETL pipelines, deduplication
- Analytics: Real-time dashboards, success tracking, performance profiling
- Developer tools: Configuration UI, plugin system

### Contributing

**Priority Areas**
1. New scraper implementations using IScraper interface
2. Storage adapters for different databases
3. CDK infrastructure and trigger mechanisms
4. Content processing and monitoring tools

**Requirements**
- Follow existing interface patterns and dependency injection
- Include comprehensive tests and documentation
- Maintain backward compatibility
- Review `/plan/architecture.md` for patterns and conventions

## Support

For questions, issues, or contributions, please refer to the project's issue tracker and contribution guidelines.
