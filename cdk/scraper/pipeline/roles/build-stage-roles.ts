import * as iam from 'aws-cdk-lib/aws-iam';
import * as ecr from 'aws-cdk-lib/aws-ecr';
import * as secretsmanager from 'aws-cdk-lib/aws-secretsmanager';
import { Construct } from 'constructs';

export interface BuildStageRoleProps {
  ecrRepository: ecr.IRepository;
  dockerHubUsernameSecret: secretsmanager.ISecret;
  dockerHubPasswordSecret: secretsmanager.ISecret;
  environment: string;
}

/**
 * Creates and configures roles for the build stage
 * @property buildRole Role for CodeBuild to build and push Docker images
 */
export class BuildStageRoles extends Construct {
  public buildRole: iam.Role;

  constructor(scope: Construct, id: string, props: BuildStageRoleProps) {
    super(scope, id);
    this.createBuildRole(props)
      .grantEcrAccess(props)
      .grantSecretsAccess(props)
      .grantEcrLogin();
  }

  /**
   * Create the base build role
   * @param props Role properties
   * @returns BuildStageRoles
   */
  private createBuildRole(props: BuildStageRoleProps): BuildStageRoles {
    this.buildRole = new iam.Role(this, `ScraperImageBuildRole-${props.environment}`, {
      assumedBy: new iam.ServicePrincipal('codebuild.amazonaws.com'),
      description: 'Role for CodeBuild to build Docker images and push to ECR',
    });
    return this;
  }

  /**
   * Grant ECR pull/push permissions
   * @param props Role properties
   * @returns BuildStageRoles
   */
  private grantEcrAccess(props: BuildStageRoleProps): BuildStageRoles {
    props.ecrRepository.grantPullPush(this.buildRole);
    return this;
  }

  /**
   * Grant access to DockerHub secrets
   * @param props Role properties
   * @returns BuildStageRoles
   */
  private grantSecretsAccess(props: BuildStageRoleProps): BuildStageRoles {
    props.dockerHubUsernameSecret.grantRead(this.buildRole);
    props.dockerHubPasswordSecret.grantRead(this.buildRole);
    return this;
  }

  /**
   * Grant ECR login permissions
   * @returns BuildStageRoles
   */
  private grantEcrLogin(): BuildStageRoles {
    this.buildRole.addToPolicy(new iam.PolicyStatement({
      actions: ["ecr:GetAuthorizationToken"],
      resources: ["*"], // Required for GetAuthorizationToken
    }));
    return this;
  }
}
