import * as cdk from 'aws-cdk-lib';
import * as codepipeline from 'aws-cdk-lib/aws-codepipeline';
import * as codepipeline_actions from 'aws-cdk-lib/aws-codepipeline-actions';
import * as secretsmanager from 'aws-cdk-lib/aws-secretsmanager';
import * as lambda from 'aws-cdk-lib/aws-lambda'; 
import * as ecr from 'aws-cdk-lib/aws-ecr'; 
import * as s3 from 'aws-cdk-lib/aws-s3';
import { Construct } from 'constructs';
import { SourceStageConstruct } from './stages/source-stage-construct'; 
import { BuildStageConstruct } from './stages/build-stage-construct'; 
import { DeployStageConstruct } from './stages/deploy-stage-construct'; 
import { Environment, EnvironmentConfig } from '../../config/environments';

/**
 * ScraperPipelineStackProps
 * Properties for the Scraper Pipeline stack
 * @property lambdaFunction Lambda function to deploy
 * @property ecrRepoName Name of the ECR repository
 * @property environment Target deployment environment
 * @property environmentConfig Environment-specific configuration
 */
interface ScraperPipelineStackProps extends cdk.StackProps {
    readonly lambdaFunction: lambda.Function;
    readonly ecrRepoName: string;
    readonly environment: Environment;
    readonly environmentConfig: EnvironmentConfig;
}

/**
 * ScraperPipelineStack
 * Stack that creates a CI/CD pipeline for the Scraper Lambda function
 */
export class ScraperPipelineStack extends cdk.Stack {
    private pipeline: codepipeline.Pipeline;
    private artifactBucket: s3.Bucket;
    private secrets: {
        githubOwner: secretsmanager.ISecret;
        githubToken: secretsmanager.ISecret;
        dockerHubUsername: secretsmanager.ISecret;
        dockerHubPassword: secretsmanager.ISecret;
    };
    private sourceAction: codepipeline_actions.GitHubSourceAction;
    private buildAction: codepipeline_actions.CodeBuildAction;
    private deployAction: codepipeline_actions.CodeBuildAction;

    /**
     * ScraperPipelineStack
     * @param scope Parent construct
     * @param id Stack identifier
     * @param props Stack properties
     */
    constructor(scope: Construct, id: string, props: ScraperPipelineStackProps) {
        super(scope, id, {
            ...props,
            tags: props.environmentConfig.tags
        });

        this.initializeSecrets(props)
            .createArtifactBucket()
            .createPipeline(props)
            .addSourceStage(props)
            .addBuildStage(props)
            .addDeployStage(props)
            .createOutputs();
    }

    /**
     * initializeSecrets
     * Initialize secrets from Secrets Manager
     * @param props Stack properties
     * @returns ScraperPipelineStack
     */
    private initializeSecrets(props: ScraperPipelineStackProps): ScraperPipelineStack {
        this.secrets = {
            githubOwner: secretsmanager.Secret.fromSecretNameV2(this, 'ScraperGitHubOwner', props.environmentConfig.secrets.github.ownerSecretName),
            githubToken: secretsmanager.Secret.fromSecretNameV2(this, 'ScraperGitHubToken', props.environmentConfig.secrets.github.tokenSecretName),
            dockerHubUsername: secretsmanager.Secret.fromSecretNameV2(this, 'DockerHubUsername', props.environmentConfig.secrets.dockerhub?.usernameSecretName || 'scraper/dockerhub/username'),
            dockerHubPassword: secretsmanager.Secret.fromSecretNameV2(this, 'DockerHubPassword', props.environmentConfig.secrets.dockerhub?.passwordSecretName || 'scraper/dockerhub/password'),
        };
        return this;
    }

    /**
     * createArtifactBucket
     * Create S3 bucket for pipeline artifacts
     * @returns ScraperPipelineStack
     */
    private createArtifactBucket(): ScraperPipelineStack {
        this.artifactBucket = new s3.Bucket(this, 'ScraperPipelineArtifactBucket', {
            removalPolicy: cdk.RemovalPolicy.DESTROY,
            autoDeleteObjects: true,
        });
        return this;
    }

    /**
     * createPipeline
     * Create the main CodePipeline
     * @param props Stack properties
     * @returns ScraperPipelineStack
     */
    private createPipeline(props: ScraperPipelineStackProps): ScraperPipelineStack {
        this.pipeline = new codepipeline.Pipeline(this, 'ScraperPipeline', {
            pipelineName: `Scraper-Pipeline-${props.environment}`,
            artifactBucket: this.artifactBucket,
            restartExecutionOnUpdate: true,
        });
        return this;
    }

    /**
     * addSourceStage
     * Add source stage to pipeline
     * @param props Stack properties
     * @returns ScraperPipelineStack
     */
    private addSourceStage(props: ScraperPipelineStackProps): ScraperPipelineStack {
        const sourceStage = new SourceStageConstruct(this, 'AppSourceStage', {
            githubOwner: this.secrets.githubOwner.secretValue.unsafeUnwrap(),
            githubRepo: props.environmentConfig.apps.scraper.github.repo,
            githubTokenSecret: this.secrets.githubToken,
            branch: props.environmentConfig.apps.scraper.github.branch,
            trigger: codepipeline_actions.GitHubTrigger.WEBHOOK,
            actionNamePrefix: `App_${props.environment}`,
        });

        this.sourceAction = sourceStage.sourceAction;

        this.pipeline.addStage({
            stageName: `AppSource_${props.environment}`,
            actions: [this.sourceAction],
        });

        return this;
    }

    /**
     * addBuildStage
     * Add build stage to pipeline
     * @param props Stack properties
     * @returns ScraperPipelineStack
     */
    private addBuildStage(props: ScraperPipelineStackProps): ScraperPipelineStack {
        const imageBuildOutput = new codepipeline.Artifact('ImageBuildOutput');
        const ecrRepository = ecr.Repository.fromRepositoryName(
            this,
            'ImportedScraperImageRepository',
            props.ecrRepoName
        );

        const buildStage = new BuildStageConstruct(this, 'BuildStage', {
            ecrRepository,
            dockerHubUsernameSecret: this.secrets.dockerHubUsername,
            dockerHubPasswordSecret: this.secrets.dockerHubPassword,
            projectName: `Scraper-Image-Build-${props.environment}`,
            description: 'Build stage for Scraper Scraper Lambda',
            environment: props.environment,
        });

        if (!this.sourceAction.actionProperties?.outputs?.[0]) {
            throw new Error('Source action outputs not found');
        }

        this.buildAction = new codepipeline_actions.CodeBuildAction({
            actionName: `Build_Scraper_Image_${props.environment}`,
            project: buildStage.pipelineProject,
            input: this.sourceAction.actionProperties.outputs[0],
            outputs: [imageBuildOutput],
        });

        this.pipeline.addStage({
            stageName: `BuildImage_${props.environment}`,
            actions: [this.buildAction],
        });

        return this;
    }

    /**
     * addDeployStage
     * Add deployment stage to pipeline
     * @param props Stack properties
     * @returns ScraperPipelineStack
     */
    private addDeployStage(props: ScraperPipelineStackProps): ScraperPipelineStack {
        if (!this.buildAction.actionProperties?.outputs?.[0]) {
            throw new Error('Build action outputs not found');
        }

        const deployStage = new DeployStageConstruct(this, 'AppDeployStage', {
            lambdaFunction: props.lambdaFunction,
            imageBuildOutput: this.buildAction.actionProperties.outputs[0],
            projectNamePrefix: 'App',
            environment: props.environment,
        });

        this.deployAction = deployStage.lambdaDeployAction;

        this.pipeline.addStage({
            stageName: `DeployImage_${props.environment}`,
            actions: [this.deployAction],
        });

        return this;
    }

    /**
     * createOutputs
     * Create CloudFormation outputs
     * @returns ScraperPipelineStack
     */
    private createOutputs(): ScraperPipelineStack {
        new cdk.CfnOutput(this, 'PipelineNameOutput', {
            value: this.pipeline.pipelineName,
            description: 'Name of the CodePipeline'
        });

        return this;
    }
  }
