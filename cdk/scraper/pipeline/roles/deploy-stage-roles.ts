import * as iam from 'aws-cdk-lib/aws-iam';
import * as lambda from 'aws-cdk-lib/aws-lambda';
import { Construct } from 'constructs';

export interface DeployStageRoleProps {
  readonly lambdaFunction: lambda.IFunction;
  readonly environment: string;
}

/**
 * Creates and configures roles for the deployment stage
 * @property deployRole Role for CodeBuild to update Lambda function code
 */
export class DeployStageRoles extends Construct {
  public deployRole: iam.Role;

  constructor(scope: Construct, id: string, props: DeployStageRoleProps) {
    super(scope, id);
    this.createDeployRole(props)
      .grantLambdaAccess(props);
  }

  /**
   * Create the base deploy role
   * @param props Role properties
   * @returns DeployStageRoles
   */
  private createDeployRole(props: DeployStageRoleProps): DeployStageRoles {
    this.deployRole = new iam.Role(this, `ScraperLambdaDeployRole-${props.environment}`, {
      assumedBy: new iam.ServicePrincipal('codebuild.amazonaws.com'),
      description: 'Role for CodeBuild to update the Lambda function code',
    });
    return this;
  }

  /**
   * Grant Lambda function access
   * @param props Role properties
   * @returns DeployStageRoles
   */
  private grantLambdaAccess(props: DeployStageRoleProps): DeployStageRoles {
    props.lambdaFunction.grantInvoke(this.deployRole);
    this.deployRole.addToPolicy(new iam.PolicyStatement({
      actions: ['lambda:UpdateFunctionCode'],
      resources: [props.lambdaFunction.functionArn],
    }));
    return this;
  }
}
