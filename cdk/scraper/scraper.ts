import * as cdk from 'aws-cdk-lib';
import * as ecr from 'aws-cdk-lib/aws-ecr';
import { Environment, EnvironmentConfig } from '../config/environments';
import { stackNames, StackType } from '../config/stack-names';
import { EcrCreateStack } from './ecr/ecr-create';
import { EcrInitialBuildStack } from './ecr/ecr-initial-build';
import { ScraperDynamoDBStack } from './dynamodb/dynamodb-stack';
import { ScraperS3Stack } from './s3/s3-stack';
import { ScraperSQSStack } from './sqs/sqs-stack';
import { ScraperLambdaStack } from './lambda/scraper-lambda-stack';
import { ScraperPipelineStack } from './pipeline/app-pipeline-stack';


/**
 * ScraperStack
 * @property app CDK App
 * @property environment Environment
 * @property envConfig EnvironmentConfig
 * @property ecrCreateStack Optional ECR repository stack for dev environment
 * @property scraperS3Stack S3 bucket stack
 * @property scraperSQSStack SQS queue stack
 * @property scraperLambdaStack Lambda function stack
 * @property ecrInitialBuildStack ECR initial build pipeline stack
 * @property appPipelineStack CI/CD pipeline stack
 */
class ScraperStack {
    private readonly app: cdk.App;
    private readonly environment: Environment;
    private readonly envConfig: EnvironmentConfig;

    public ecrCreateStack?: EcrCreateStack;
    public scraperS3Stack: ScraperS3Stack;
    public scraperSQSStack: ScraperSQSStack;
    public scraperLambdaStack: ScraperLambdaStack;
    public ecrInitialBuildStack: EcrInitialBuildStack;
    public appPipelineStack: ScraperPipelineStack;
    public ecrRepository: ecr.IRepository;
    public scraperDynamoDBStack: ScraperDynamoDBStack;

    /**
     * ScraperStack
     * @param app CDK App
     * @param environment Environment
     * @param envConfig EnvironmentConfig
     */
    constructor(app: cdk.App, environment: Environment, envConfig: EnvironmentConfig) {
        this.app = app;
        this.environment = environment;
        this.envConfig = envConfig;
        this.createEcrRepository()
            .createInitialBuildPipeline()
            .createDynamoDBStack()
            .createS3Stack()
            .createSQSStack()
            .createLambdaStack()
            .createPipeline()
            .setupDependencies();
    }

    /**
     * createEcrRepository
     * Creates the ECR repository stack in dev environment
     * or imports the existing repository in other environments
     * @returns ScraperStack
     */
    private createEcrRepository(): ScraperStack {
        if (this.environment === Environment.DEV) {
            this.ecrCreateStack = new EcrCreateStack(this.app, stackNames.generate(StackType.SCRAPER_ECR, this.environment), {
                environmentConfig: this.envConfig,
                description: 'Stack for Scraper Lambda ECR Repository (Shared across environments...)',
            });
            this.ecrRepository = this.ecrCreateStack.ecrRepository;
        } else {
            this.ecrRepository = ecr.Repository.fromRepositoryName(
                this.app,
                `${stackNames.generate(StackType.SCRAPER_ECR, this.environment)}-import`,
                this.envConfig.apps.scraper.ecr.repositoryName
            );
        }
        return this;
    }

    /**
     * createInitialBuildPipeline
     * Creates the ECR initial build pipeline stack
     * @returns ScraperStack
     */
    private createInitialBuildPipeline(): ScraperStack {
        this.ecrInitialBuildStack = new EcrInitialBuildStack(this.app, stackNames.generate(StackType.SCRAPER_ECR_INITIAL_BUILD, this.environment), {
            environment: this.environment,
            environmentConfig: this.envConfig,
            repositoryName: this.envConfig.apps.scraper.ecr.repositoryName,
            description: `Stack for Scraper Lambda Initial Build Pipeline (${this.environment})`,
        });
        return this;
    }

    /**
     * createDynamoDBStack
     * Creates the DynamoDB stack
     * @returns ScraperStack
     */
    private createDynamoDBStack(): ScraperStack {
        this.scraperDynamoDBStack = new ScraperDynamoDBStack(this.app, stackNames.generate(StackType.SCRAPER_DYNAMODB, this.environment), {
            environmentConfig: this.envConfig,
            description: `Stack for Scraper DynamoDB (${this.environment})`,
        });
        return this;
    }

    /**
     * createS3Stack
     * Creates the S3 stack
     * @returns ScraperStack
     */
    private createS3Stack(): ScraperStack {
        this.scraperS3Stack = new ScraperS3Stack(this.app, stackNames.generate(StackType.SCRAPER_S3, this.environment), {
            environment: this.environment,
            environmentConfig: this.envConfig,
            description: `Stack for Scraper S3 (${this.environment})`,
        });
        return this;
    }

    /**
     * createSQSStack
     * Creates the SQS stack
     * @returns ScraperStack
     */
    private createSQSStack(): ScraperStack {
        this.scraperSQSStack = new ScraperSQSStack(this.app, stackNames.generate(StackType.SCRAPER_SQS, this.environment), {
            environment: this.environment,
            environmentConfig: this.envConfig,
            description: `Stack for Scraper SQS (${this.environment})`,
        });
        return this;
    }

    /**
     * createLambdaStack
     * Creates the Lambda function stack
     * @returns ScraperStack
     */
    private createLambdaStack(): ScraperStack {
        this.scraperLambdaStack = new ScraperLambdaStack(this.app, stackNames.generate(StackType.SCRAPER_LAMBDA, this.environment), {
            repositoryName: this.envConfig.apps.scraper.ecr.repositoryName,
            description: `Stack for Scraper Scraper Lambda function (${this.environment})`,
            environment: this.environment,
            environmentConfig: this.envConfig,
            scrapeBucket: this.scraperS3Stack.scrapeBucket,
            scraperQueue: this.scraperSQSStack.scraperQueue,
        });
        return this;
    }

    /**
     * createPipeline
     * Creates the CI/CD pipeline stack
     * @returns ScraperStack
     */
    private createPipeline(): ScraperStack {
        this.appPipelineStack = new ScraperPipelineStack(this.app, stackNames.generate(StackType.SCRAPER_PIPELINE, this.environment), {
            ecrRepoName: this.envConfig.apps.scraper.ecr.repositoryName,
            lambdaFunction: this.scraperLambdaStack.lambdaFunction,
            description: `Stack for Scraper Scraper Lambda CI/CD Pipeline (${this.environment})`,
            environment: this.environment,
            environmentConfig: this.envConfig,
        });
        return this;
    }

    /**
     * setupDependencies
     * Sets up stack dependencies
     * @returns ScraperStack
     */
    private setupDependencies(): ScraperStack {
        if (this.environment === Environment.DEV && this.ecrCreateStack) {
            this.scraperLambdaStack.addDependency(this.ecrCreateStack);
        }
        // In all environments, Lambda needs to wait for initial build
        this.scraperLambdaStack.addDependency(this.ecrInitialBuildStack);
        // Pipeline needs to wait for Lambda
        this.appPipelineStack.addDependency(this.scraperLambdaStack);
        
        // Add dependency on DynamoDB stack if provided
        if (this.scraperDynamoDBStack) {
            this.scraperLambdaStack.addDependency(this.scraperDynamoDBStack);
        }
        
        // Add dependency on SQS stack - Lambda needs SQS queue to be created first
        this.scraperLambdaStack.addDependency(this.scraperSQSStack);
        
        return this;
    }
}

export default ScraperStack;

