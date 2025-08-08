import * as cdk from 'aws-cdk-lib';
import * as s3 from 'aws-cdk-lib/aws-s3';
import { Construct } from 'constructs';
import { Environment, EnvironmentConfig } from '../../config/environments';

/**
 * ScraperS3StackProps
 * Properties for the S3 stack
 * @property environment Target deployment environment
 * @property environmentConfig Environment-specific configuration
 */
export interface ScraperS3StackProps extends cdk.StackProps {
    environment: Environment;
    environmentConfig: EnvironmentConfig;
}

/**
 * ScraperS3Stack
 * Stack that creates S3 buckets for the Scraper application
 * @property scrapeBucket S3 bucket for storing scraped content
 */
export class ScraperS3Stack extends cdk.Stack {
    public readonly scrapeBucket: s3.Bucket;

    /**
     * ScraperS3Stack
     * @param scope Parent construct
     * @param id Stack identifier
     * @param props Stack properties
     */
    constructor(scope: Construct, id: string, props: ScraperS3StackProps) {
        super(scope, id, {
            ...props,
            tags: props.environmentConfig.tags
        });

        this.scrapeBucket = this.createScrapeBucket(props);
        this.createOutputs(id);
    }

    /**
     * Creates the S3 bucket for storing scraped markdown results
     * @param props Stack properties
     * @returns s3.Bucket
     */
    private createScrapeBucket(props: ScraperS3StackProps): s3.Bucket {
        const bucketName = props.environmentConfig.apps.scraper.environmentVariables.SCRAPES_S3_BUCKET_NAME;
        
        // Set environment-specific settings
        const isProd = props.environment === 'prod';
        
        const bucket = new s3.Bucket(this, 'ScrapeBucket', {
            bucketName,
            removalPolicy: isProd ? cdk.RemovalPolicy.RETAIN : cdk.RemovalPolicy.DESTROY,
            autoDeleteObjects: !isProd, // Enable auto-delete for non-prod environments
            lifecycleRules: [
                {
                    expiration: cdk.Duration.days(isProd ? 7 : 3),
                    prefix: 'scrapes/'
                }
            ]
        });
        
        return bucket;
    }

    /**
     * Creates CloudFormation outputs for the S3 stack
     * @param id Stack identifier
     */
    private createOutputs(id: string): void {
        new cdk.CfnOutput(this, 'ScrapeBucketName', {
            value: this.scrapeBucket.bucketName,
            description: 'Name of the S3 bucket for storing scraped content',
            exportName: `${id}-ScrapeBucketName`
        });

        new cdk.CfnOutput(this, 'ScrapeBucketArn', {
            value: this.scrapeBucket.bucketArn,
            description: 'ARN of the S3 bucket for storing scraped content',
            exportName: `${id}-ScrapeBucketArn`
        });
    }
}
