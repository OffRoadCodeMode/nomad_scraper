import * as iam from 'aws-cdk-lib/aws-iam';
import * as s3 from 'aws-cdk-lib/aws-s3';
import * as sqs from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';

export interface ScraperLambdaRoleProps {
    scrapeBucket: s3.IBucket;
    dynamoTableName: string;
    ecrRepositoryArn: string;
    environment: string;
    scraperQueue?: sqs.IQueue;
}

/**
 * Creates and configures roles for the Scraper Lambda function
 * @property lambdaRole Role for Lambda function execution with S3, DynamoDB, and ECR access
 */
export class ScraperLambdaRoles extends Construct {
    public lambdaRole: iam.Role;

    constructor(scope: Construct, id: string, props: ScraperLambdaRoleProps) {
        super(scope, id);
        this.createLambdaRole(props)
            .grantS3Access(props)
            .grantDynamoAccess(props)
            .grantEcrAccess(props)
            .grantSqsAccess(props);
    }

    /**
     * Create the base Lambda execution role
     * @param props Role properties
     * @returns ScraperLambdaRoles
     */
    private createLambdaRole(props: ScraperLambdaRoleProps): ScraperLambdaRoles {
        this.lambdaRole = new iam.Role(this, `ScraperLambdaExecutionRole-${props.environment}`, {
            assumedBy: new iam.ServicePrincipal('lambda.amazonaws.com'),
            description: 'Role for Scraper Lambda to access S3 and DynamoDB',
            managedPolicies: [
                iam.ManagedPolicy.fromAwsManagedPolicyName('service-role/AWSLambdaBasicExecutionRole'),
            ],
        });
        return this;
    }

    /**
     * Grant S3 bucket access
     * @param props Role properties
     * @returns ScraperLambdaRoles
     */
    private grantS3Access(props: ScraperLambdaRoleProps): ScraperLambdaRoles {
        // Grant permissions using the bucket's grantPut method
        props.scrapeBucket.grantPut(this.lambdaRole);
        return this;
    }

    /**
     * Grant DynamoDB table access
     * @param props Role properties
     * @returns ScraperLambdaRoles
     */
    private grantDynamoAccess(props: ScraperLambdaRoleProps): ScraperLambdaRoles {
        this.lambdaRole.addToPolicy(new iam.PolicyStatement({
            effect: iam.Effect.ALLOW,
            actions: [
                'dynamodb:PutItem'
            ],
            resources: [`arn:aws:dynamodb:*:*:table/${props.dynamoTableName}`],
        }));
        return this;
    }

    /**
     * Grant ECR repository access
     * @param props Role properties
     * @returns ScraperLambdaRoles
     */
    private grantEcrAccess(props: ScraperLambdaRoleProps): ScraperLambdaRoles {
        this.lambdaRole.addToPolicy(new iam.PolicyStatement({
            effect: iam.Effect.ALLOW,
            actions: [
                'ecr:BatchCheckLayerAvailability',
                'ecr:GetDownloadUrlForLayer',
                'ecr:BatchGetImage',
            ],
            resources: [props.ecrRepositoryArn],
        }));
        return this;
    }

    /**
     * Grant SQS queue access
     * @param props Role properties
     * @returns ScraperLambdaRoles
     */
    private grantSqsAccess(props: ScraperLambdaRoleProps): ScraperLambdaRoles {
        if (props.scraperQueue) {
            // Grant permissions using the queue's grant methods
            props.scraperQueue.grantConsumeMessages(this.lambdaRole);
        }
        return this;
    }
}
