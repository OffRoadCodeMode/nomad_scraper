import * as cdk from 'aws-cdk-lib';
import * as codebuild from 'aws-cdk-lib/aws-codebuild';
import * as ecr from 'aws-cdk-lib/aws-ecr';
import * as secretsmanager from 'aws-cdk-lib/aws-secretsmanager';
import { Construct } from 'constructs';
import { BuildStageRoles } from '../roles/build-stage-roles';

export interface BuildStageConstructProps {
  readonly ecrRepository: ecr.IRepository;
  readonly dockerHubUsernameSecret: secretsmanager.ISecret;
  readonly dockerHubPasswordSecret: secretsmanager.ISecret;
  readonly projectName: string;
  readonly description: string;
  readonly environment: string;
}

/**
 * Construct that creates a CodeBuild project for building Docker images
 * @property pipelineProject The CodeBuild project for building images
 */
export class BuildStageConstruct extends Construct {
  public pipelineProject: codebuild.PipelineProject;
  private buildRoles: BuildStageRoles;
  private readonly props: BuildStageConstructProps;

  constructor(scope: Construct, id: string, props: BuildStageConstructProps) {
    super(scope, id);
    this.props = props;
    this.createBuildRoles()
      .createBuildProject();
  }

  /**
   * Create the IAM roles for the build stage
   * @returns BuildStageConstruct
   */
  private createBuildRoles(): BuildStageConstruct {
    this.buildRoles = new BuildStageRoles(this, 'BuildRoles', {
      ecrRepository: this.props.ecrRepository,
      dockerHubUsernameSecret: this.props.dockerHubUsernameSecret,
      dockerHubPasswordSecret: this.props.dockerHubPasswordSecret,
      environment: this.props.environment,
    });
    return this;
  }

  /**
   * Create the CodeBuild project for building Docker images
   * @returns BuildStageConstruct
   */
  private createBuildProject(): BuildStageConstruct {
    this.pipelineProject = new codebuild.PipelineProject(this, 'BuildProject', {
      role: this.buildRoles.buildRole,
      projectName: `${this.props.projectName}-${this.props.environment}`,
      description: this.props.description,
      environment: {
        buildImage: codebuild.LinuxBuildImage.STANDARD_7_0,
        privileged: true,
        computeType: codebuild.ComputeType.SMALL,
        environmentVariables: {
          AWS_ACCOUNT_ID: { value: cdk.Aws.ACCOUNT_ID },
          AWS_DEFAULT_REGION: { value: cdk.Aws.REGION },
          ECR_REPOSITORY_URI: { value: this.props.ecrRepository.repositoryUri },
          ENVIRONMENT: { value: this.props.environment },
          DOCKERHUB_USERNAME: { value: this.props.dockerHubUsernameSecret.secretArn, type: codebuild.BuildEnvironmentVariableType.SECRETS_MANAGER },
          DOCKERHUB_PASSWORD: { value: this.props.dockerHubPasswordSecret.secretArn, type: codebuild.BuildEnvironmentVariableType.SECRETS_MANAGER },
        },
      },
      buildSpec: this.createBuildSpec(),
    });
    return this;
  }

  /**
   * Create the build specification for Docker image builds
   * @returns BuildSpec
   */
  private createBuildSpec(): codebuild.BuildSpec {
    return codebuild.BuildSpec.fromObject({
      version: '0.2',
      phases: {
        pre_build: {
          commands: [
            'echo Logging in to Docker Hub to avoid rate limits...',
            'echo $DOCKERHUB_PASSWORD | docker login --username $DOCKERHUB_USERNAME --password-stdin',
            'echo Logging in to Amazon ECR...',
            'aws ecr get-login-password --region $AWS_DEFAULT_REGION | docker login --username AWS --password-stdin $ECR_REPOSITORY_URI',
            'echo Setting image tags...',
            'IMAGE_TAG=$(echo $CODEBUILD_RESOLVED_SOURCE_VERSION | cut -c 1-7)',
            'echo Commit tag: $IMAGE_TAG',
            'echo Environment tag: $ENVIRONMENT'
          ],
        },
        build: {
          commands: [
            'echo Building Lambda Docker image for linux/amd64...',
            'echo Build context: $(pwd)',
            'docker buildx build --platform linux/amd64 --provenance=false -t $ECR_REPOSITORY_URI:$IMAGE_TAG -t $ECR_REPOSITORY_URI:latest -t $ECR_REPOSITORY_URI:$ENVIRONMENT .',
            'echo Build completed successfully'
          ],
        },
        post_build: {
          commands: [
            'echo Starting image push to ECR...',
            'docker push $ECR_REPOSITORY_URI:$IMAGE_TAG',
            'docker push $ECR_REPOSITORY_URI:latest',
            'docker push $ECR_REPOSITORY_URI:$ENVIRONMENT',
            'echo Successfully pushed Lambda image to ECR',
            'echo Creating imageDetail.json file for Lambda deployment...',
            `printf '{"ImageURI":"%s"}' "$ECR_REPOSITORY_URI:$ENVIRONMENT" > imageDetail.json`,
          ],
        },
      },
      artifacts: {
        files: ['imageDetail.json'],
      },
    });
  }
}
