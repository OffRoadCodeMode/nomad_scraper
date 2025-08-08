import * as cdk from 'aws-cdk-lib';
import * as lambda from 'aws-cdk-lib/aws-lambda';
import * as lambdaEventSources from 'aws-cdk-lib/aws-lambda-event-sources';
import * as ecr from 'aws-cdk-lib/aws-ecr';
import * as iam from 'aws-cdk-lib/aws-iam';
import * as s3 from 'aws-cdk-lib/aws-s3';
import * as sqs from 'aws-cdk-lib/aws-sqs';
import * as logs from 'aws-cdk-lib/aws-logs';
import { Construct } from 'constructs';
import { ScraperLambdaRoles } from './roles/scraper-lambda-iam-roles';
import { Environment, EnvironmentConfig } from '../../config/environments';

/**
 * ScraperLambdaStackProps
 * Properties for the Scraper Lambda stack
 * @property environment Target deployment environment
 * @property environmentConfig Environment-specific configuration
 * @property repositoryName Name of the ECR repository containing the Lambda image
 * @property scrapeBucket S3 bucket for storing scraped content
 * @property scraperQueue SQS queue for triggering the Lambda function
 */
interface ScraperLambdaStackProps extends cdk.StackProps {
    environment: Environment;
    environmentConfig: EnvironmentConfig;
    repositoryName: string;
    scrapeBucket: s3.IBucket;
    scraperQueue: sqs.IQueue;
}

/**
 * ScraperLambdaStack
 * Stack that creates a Lambda function for web scraping using a container image
 * @property lambdaFunction The created Lambda function
 */
export class ScraperLambdaStack extends cdk.Stack {
    public lambdaFunction: lambda.Function;
    public lambdaExecutionRole: iam.Role;
    private lambdaCode: lambda.EcrImageCode;
    private environmentVariables: { [key: string]: string };
    public ecrRepository: ecr.IRepository;
    private scrapeBucket: s3.IBucket;
    private scraperQueue: sqs.IQueue;

    /**
     * ScraperLambdaStack
     * @param scope Parent construct
     * @param id Stack identifier
     * @param props Stack properties
     */
    constructor(scope: Construct, id: string, props: ScraperLambdaStackProps) {
        super(scope, id, {
            ...props,
            tags: props.environmentConfig.tags
        });

        // Set the S3 bucket and SQS queue from props
        this.scrapeBucket = props.scrapeBucket;
        this.scraperQueue = props.scraperQueue;

        this.initializeEnvironmentVariables(props)
            .importEcrRepository(props)
            .createLambdaCode(props)
            .createLambdaRole(props)
            .createLambdaFunction(props, id)
            .addSqsEventSource();
    }

    /**
     * Initialize environment variables for the Lambda function
     * @param props Stack properties
     * @returns ScraperLambdaStack
     */
    private initializeEnvironmentVariables(props: ScraperLambdaStackProps): ScraperLambdaStack {
        this.environmentVariables = {
            ...props.environmentConfig.apps.scraper.environmentVariables,
            'CRAWL4_AI_BASE_DIRECTORY': '/tmp/crawl4ai',
            'PLAYWRIGHT_BROWSERS_PATH': '/opt/playwright',
            'S3_BUCKET_NAME': this.scrapeBucket.bucketName
        };
        return this;
    }



    /**
     * Import ECR repository
     * @param props Stack properties
     * @returns ScraperLambdaStack
     */
    private importEcrRepository(props: ScraperLambdaStackProps): ScraperLambdaStack {
        this.ecrRepository = ecr.Repository.fromRepositoryName(
            this,
            'ImportedScraperLambdaImageRepository',
            props.repositoryName
        );
        return this;
    }

    /**
     * Create Lambda code from ECR image
     * @param props Stack properties
     * @returns ScraperLambdaStack
     */
    private createLambdaCode(props: ScraperLambdaStackProps): ScraperLambdaStack {
        this.lambdaCode = lambda.Code.fromEcrImage(this.ecrRepository, {
            tagOrDigest: props.environment,  // Use environment name as tag
        });
        return this;
    }

    /**
     * Create Lambda execution role
     * @param props Stack properties
     * @returns ScraperLambdaStack
     */
    private createLambdaRole(props: ScraperLambdaStackProps): ScraperLambdaStack {
        const lambdaRoles = new ScraperLambdaRoles(this, 'LambdaRoles', {
            scrapeBucket: this.scrapeBucket,
            dynamoTableName: this.environmentVariables.DYNAMODB_TABLE_NAME,
            ecrRepositoryArn: this.ecrRepository.repositoryArn,
            environment: props.environment,
            scraperQueue: this.scraperQueue,
        });
        this.lambdaExecutionRole = lambdaRoles.lambdaRole;
        return this;
    }

    /**
     * Create Lambda function
     * @param props Stack properties
     * @param id Stack identifier
     * @returns ScraperLambdaStack
     */
    private createLambdaFunction(props: ScraperLambdaStackProps, id: string): ScraperLambdaStack {
        this.lambdaFunction = new lambda.Function(this, 'ScraperLambdaFunction', {
            code: this.lambdaCode,
            handler: lambda.Handler.FROM_IMAGE,
            runtime: lambda.Runtime.FROM_IMAGE,
            role: this.lambdaExecutionRole,
            timeout: cdk.Duration.minutes(props.environmentConfig.apps.scraper.lambda.timeout),
            memorySize: props.environmentConfig.apps.scraper.lambda.memorySize,
            environment: this.environmentVariables,
            logRetention: logs.RetentionDays.ONE_WEEK,
            tracing: lambda.Tracing.ACTIVE // Enable X-Ray tracing
        });

        this.createOutputs(id);
        return this;
    }



    /**
     * createOutputs
     * Creates CloudFormation outputs for the stack
     * @param id Stack identifier
     * @returns ScraperLambdaStack
     */
    private createOutputs(id: string): ScraperLambdaStack {
        new cdk.CfnOutput(this, 'LambdaFunctionArn', {
            value: this.lambdaFunction.functionArn,
            description: 'ARN of the Lambda function',
            exportName: `${id}-FunctionArn`
        });

        new cdk.CfnOutput(this, 'LambdaFunctionName', {
            value: this.lambdaFunction.functionName,
            description: 'Name of the Lambda function',
            exportName: `${id}-FunctionName`
        });

        return this;
    }

    /**
     * addSqsEventSource
     * Adds SQS event source to trigger the Lambda function
     * @returns ScraperLambdaStack
     */
    private addSqsEventSource(): ScraperLambdaStack {
        // Add SQS event source with batch configuration for ~10 URLs per batch
        this.lambdaFunction.addEventSource(new lambdaEventSources.SqsEventSource(this.scraperQueue, {
            batchSize: 1, // Process one message at a time (each message contains ~10 URLs)
            maxBatchingWindow: cdk.Duration.seconds(5), // Wait up to 5 seconds for batching
            reportBatchItemFailures: true, // Enable partial batch failure reporting
            maxConcurrency: 5, // Limit concurrent executions to manage resource usage
        }));

        return this;
    }
}
