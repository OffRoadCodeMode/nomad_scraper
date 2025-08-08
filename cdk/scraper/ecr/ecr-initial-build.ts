import * as cdk from 'aws-cdk-lib';
import * as ecr from 'aws-cdk-lib/aws-ecr';
import * as codepipeline from 'aws-cdk-lib/aws-codepipeline';
import * as codepipeline_actions from 'aws-cdk-lib/aws-codepipeline-actions';
import * as secretsmanager from 'aws-cdk-lib/aws-secretsmanager';
import { Construct } from 'constructs';
import { SourceStageConstruct } from '../pipeline/stages/source-stage-construct';
import { BuildStageConstruct } from '../pipeline/stages/build-stage-construct';
import { EnvironmentConfig } from '../../config/environments'; 

interface EcrInitialBuildStackProps extends cdk.StackProps {
  readonly environment: string;
  readonly environmentConfig: EnvironmentConfig;
  readonly repositoryName: string;
}

/**
 * Stack that creates a pipeline for initial ECR image builds
 * @property initialBuildPipelineName The name of the initial build pipeline
 */
export class EcrInitialBuildStack extends cdk.Stack {
  public initialBuildPipelineName?: string;
  private pipeline: codepipeline.Pipeline;
  private ecrRepository: ecr.IRepository;
  private sourceStage: SourceStageConstruct;
  private buildStage: BuildStageConstruct;
  private readonly props: EcrInitialBuildStackProps;
  private secrets: {
    githubOwner: secretsmanager.ISecret;
    githubToken: secretsmanager.ISecret;
    dockerHubUsername: secretsmanager.ISecret;
    dockerHubPassword: secretsmanager.ISecret;
  };

  constructor(scope: Construct, id: string, props: EcrInitialBuildStackProps) {
    super(scope, id, props);
    this.props = props;
    this.createSecrets()
      .createPipeline()
      .createEcrRepository()
      .createSourceStage()
      .createBuildStage()
      .createOutputs();
  }

  /**
   * Create the secrets needed for the pipeline
   * @returns EcrInitialBuildStack
   */
  private createSecrets(): EcrInitialBuildStack {
    this.secrets = {
      githubOwner: secretsmanager.Secret.fromSecretNameV2(this, 'InitialBuildGitHubOwner',
        this.props.environmentConfig.secrets.github.ownerSecretName
      ),
      githubToken: secretsmanager.Secret.fromSecretNameV2(this, 'InitialBuildGitHubToken',
        this.props.environmentConfig.secrets.github.tokenSecretName
      ),
      dockerHubUsername: secretsmanager.Secret.fromSecretNameV2(this, 'InitialBuildDockerHubUsername',
        this.props.environmentConfig.secrets.dockerhub?.usernameSecretName || ''
      ),
      dockerHubPassword: secretsmanager.Secret.fromSecretNameV2(this, 'InitialBuildDockerHubPassword',
        this.props.environmentConfig.secrets.dockerhub?.passwordSecretName || ''
      ),
    };
    return this;
  }

  /**
   * Create the initial build pipeline
   * @returns EcrInitialBuildStack
   */
  private createPipeline(): EcrInitialBuildStack {
    this.pipeline = new codepipeline.Pipeline(this, 'InitialBuildPipeline', {
      pipelineName: `Scraper-InitialBuild-Pipeline-${this.props.environment}`,
      crossAccountKeys: false,
      restartExecutionOnUpdate: true,
    });
    return this;
  }

  /**
   * Create the ECR repository reference
   * @returns EcrInitialBuildStack
   */
  private createEcrRepository(): EcrInitialBuildStack {
    this.ecrRepository = ecr.Repository.fromRepositoryName(
      this,
      'ImportedScraperImageRepository',
      this.props.repositoryName
    );
    return this;
  }

  /**
   * Create the source stage for the pipeline
   * @returns EcrInitialBuildStack
   */
  private createSourceStage(): EcrInitialBuildStack {
    this.sourceStage = new SourceStageConstruct(this, 'InitialSourceStage', {
      githubOwner: this.secrets.githubOwner.secretValue.unsafeUnwrap(),
      githubRepo: this.props.environmentConfig.apps.scraper.github.repo,
      githubTokenSecret: this.secrets.githubToken,
      branch: this.props.environmentConfig.apps.scraper.github.branch,
      trigger: codepipeline_actions.GitHubTrigger.NONE,
      actionNamePrefix: 'Initial',
    });

    this.pipeline.addStage({
      stageName: 'InitialSource',
      actions: [this.sourceStage.sourceAction],
    });
    return this;
  }

  /**
   * Create the build stage for the pipeline
   * @returns EcrInitialBuildStack
   */
  private createBuildStage(): EcrInitialBuildStack {
    this.buildStage = new BuildStageConstruct(this, 'InitialBuildStage', {
      ecrRepository: this.ecrRepository,
      dockerHubUsernameSecret: this.secrets.dockerHubUsername,
      dockerHubPasswordSecret: this.secrets.dockerHubPassword,
      projectName: 'Scraper-Image-Build',
      description: 'Builds the Docker image for the Scraper  function',
      environment: this.props.environment,
    });

    const buildAction = new codepipeline_actions.CodeBuildAction({
      actionName: 'Build_Initial_Image',
      project: this.buildStage.pipelineProject, 
      input: this.sourceStage.sourceOutput,
    });

    this.pipeline.addStage({
      stageName: 'InitialBuildImage',
      actions: [buildAction],
    });
    return this;
  }

  /**
   * Create the CloudFormation outputs
   * @returns EcrInitialBuildStack
   */
  private createOutputs(): EcrInitialBuildStack {
    this.initialBuildPipelineName = this.pipeline.pipelineName;

    new cdk.CfnOutput(this, 'InitialBuildPipelineName', {
      value: this.pipeline.pipelineName,
      description: 'Name of the initial build pipeline',
      exportName: `ScraperInitialBuildPipelineName-${this.props.environment}`,
    });

    new cdk.CfnOutput(this, 'InitialBuildPipelineNameOutput', {
      value: this.initialBuildPipelineName,
      description: 'Name of the pipeline to run manually for the initial image build',
    });
    return this;
  }
}
