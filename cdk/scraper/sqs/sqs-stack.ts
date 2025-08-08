import * as cdk from 'aws-cdk-lib';
import * as sqs from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';
import { Environment, EnvironmentConfig } from '../../config/environments';

/**
 * ScraperSQSStackProps
 * Properties for the Scraper SQS stack
 * @property environment Target deployment environment
 * @property environmentConfig Environment-specific configuration
 */
interface ScraperSQSStackProps extends cdk.StackProps {
    environment: Environment;
    environmentConfig: EnvironmentConfig;
}

/**
 * ScraperSQSStack
 * Stack that creates SQS queue for triggering scraper Lambda function
 * @property scraperQueue The created SQS queue for scraper requests
 * @property deadLetterQueue Dead letter queue for failed messages
 */
export class ScraperSQSStack extends cdk.Stack {
    public scraperQueue: sqs.Queue;
    public deadLetterQueue: sqs.Queue;

    /**
     * ScraperSQSStack
     * @param scope Parent construct
     * @param id Stack identifier
     * @param props Stack properties
     */
    constructor(scope: Construct, id: string, props: ScraperSQSStackProps) {
        super(scope, id, {
            ...props,
            tags: props.environmentConfig.tags
        });

        this.createDeadLetterQueue(props)
            .createScraperQueue(props)
            .createOutputs(id);
    }

    /**
     * createDeadLetterQueue
     * Creates the dead letter queue for failed messages
     * @param props Stack properties
     * @returns ScraperSQSStack
     */
    private createDeadLetterQueue(props: ScraperSQSStackProps): ScraperSQSStack {
        this.deadLetterQueue = new sqs.Queue(this, 'ScraperDeadLetterQueue', {
            queueName: `scraper-dlq-${props.environment}`,
            // Retain messages for 14 days in DLQ
            retentionPeriod: cdk.Duration.days(14),
            // Enable encryption
            encryption: sqs.QueueEncryption.SQS_MANAGED
        });

        return this;
    }

    /**
     * createScraperQueue
     * Creates the main SQS queue for scraper requests
     * @param props Stack properties
     * @returns ScraperSQSStack
     */
    private createScraperQueue(props: ScraperSQSStackProps): ScraperSQSStack {
        this.scraperQueue = new sqs.Queue(this, 'ScraperQueue', {
            queueName: `scraper-queue-${props.environment}`,
            // Visibility timeout for reasonable retry frequency
            visibilityTimeout: cdk.Duration.minutes(3),
            // Message retention for 4 days
            retentionPeriod: cdk.Duration.days(4),
            // Receive message wait time for long polling
            receiveMessageWaitTime: cdk.Duration.seconds(20),
            // Dead letter queue configuration
            deadLetterQueue: {
                queue: this.deadLetterQueue,
                maxReceiveCount: 3 // Retry up to 3 times before sending to DLQ
            },
            // Enable encryption
            encryption: sqs.QueueEncryption.SQS_MANAGED
        });

        return this;
    }

    /**
     * createOutputs
     * Creates CloudFormation outputs for the stack
     * @param id Stack identifier
     * @returns ScraperSQSStack
     */
    private createOutputs(id: string): ScraperSQSStack {
        new cdk.CfnOutput(this, 'ScraperQueueUrl', {
            value: this.scraperQueue.queueUrl,
            description: 'URL of the scraper SQS queue',
            exportName: `${id}-QueueUrl`
        });

        new cdk.CfnOutput(this, 'ScraperQueueArn', {
            value: this.scraperQueue.queueArn,
            description: 'ARN of the scraper SQS queue',
            exportName: `${id}-QueueArn`
        });

        new cdk.CfnOutput(this, 'ScraperQueueName', {
            value: this.scraperQueue.queueName,
            description: 'Name of the scraper SQS queue',
            exportName: `${id}-QueueName`
        });

        new cdk.CfnOutput(this, 'DeadLetterQueueUrl', {
            value: this.deadLetterQueue.queueUrl,
            description: 'URL of the dead letter queue',
            exportName: `${id}-DLQUrl`
        });

        return this;
    }
}
