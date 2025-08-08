import * as codepipeline from 'aws-cdk-lib/aws-codepipeline';
import * as codepipeline_actions from 'aws-cdk-lib/aws-codepipeline-actions';
import * as codebuild from 'aws-cdk-lib/aws-codebuild';
import * as lambda from 'aws-cdk-lib/aws-lambda';
import { Construct } from 'constructs';
import { DeployStageRoles } from '../roles/deploy-stage-roles';

export interface DeployStageConstructProps {
  /** The Lambda function to deploy to. */
  readonly lambdaFunction: lambda.IFunction;
  /** The input artifact from the build stage containing imageDetail.json */
  readonly imageBuildOutput: codepipeline.Artifact;
  /** Optional prefix for resource names to ensure uniqueness */
  readonly projectNamePrefix?: string;
  /** Environment (dev/staging/prod) */
  readonly environment: string;
}

/**
 * Construct that creates a CodeBuild project for deploying Lambda functions
 * @property lambdaDeployAction The CodePipeline action for deploying Lambda
 */
export class DeployStageConstruct extends Construct {
  public lambdaDeployAction: codepipeline_actions.CodeBuildAction;
  private deployProject: codebuild.PipelineProject;
  private deployRoles: DeployStageRoles;
  private readonly props: DeployStageConstructProps;

  constructor(scope: Construct, id: string, props: DeployStageConstructProps) {
    super(scope, id);
    this.props = props;
    this.createDeployRoles()
      .createDeployProject()
      .createDeployAction();
  }

  /**
   * Create the IAM roles for the deploy stage
   * @returns DeployStageConstruct
   */
  private createDeployRoles(): DeployStageConstruct {
    this.deployRoles = new DeployStageRoles(this, 'DeployRoles', {
      lambdaFunction: this.props.lambdaFunction,
      environment: this.props.environment,
    });
    return this;
  }

  /**
   * Create the CodeBuild project for Lambda deployment
   * @returns DeployStageConstruct
   */
  private createDeployProject(): DeployStageConstruct {
    const prefix = this.props.projectNamePrefix ?? 'App';

    this.deployProject = new codebuild.PipelineProject(this, 'DeployProject', {
      role: this.deployRoles.deployRole,
      projectName: `Scraper-Lambda-${prefix}-Deploy-${this.props.environment}`,
      description: `Deploys the new image to the Scraper Lambda function (${prefix})`,
      environment: {
        buildImage: codebuild.LinuxBuildImage.STANDARD_7_0,
        computeType: codebuild.ComputeType.SMALL,
        environmentVariables: {
          LAMBDA_FUNCTION_NAME: { value: this.props.lambdaFunction.functionName },
        },
      },
      buildSpec: this.createBuildSpec(),
    });
    return this;
  }

  /**
   * Create the build specification for Lambda deployment
   * @returns BuildSpec
   */
  private createBuildSpec(): codebuild.BuildSpec {
    return codebuild.BuildSpec.fromObject({
      version: '0.2',
      phases: {
        build: {
          commands: [
            'echo Reading image URI from imageDetail.json...',
            'apt-get update && apt-get install -y jq || echo "jq already installed or apt failed"',
            `IMAGE_URI=$(jq -r '.ImageURI' imageDetail.json)`,
            'echo "Updating Lambda function $LAMBDA_FUNCTION_NAME with image $IMAGE_URI..."',
            `aws lambda update-function-code --function-name $LAMBDA_FUNCTION_NAME --image-uri $IMAGE_URI`,
            'echo Lambda function update initiated.',
          ],
        },
      },
    });
  }

  /**
   * Create the CodePipeline action for deployment
   * @returns DeployStageConstruct
   */
  private createDeployAction(): DeployStageConstruct {
    const prefix = this.props.projectNamePrefix ?? 'App';

    this.lambdaDeployAction = new codepipeline_actions.CodeBuildAction({
      actionName: `Deploy_Lambda_${prefix}_${this.props.environment}`,
      project: this.deployProject,
      input: this.props.imageBuildOutput,
      runOrder: 1,
    });
    return this;
  }
}
