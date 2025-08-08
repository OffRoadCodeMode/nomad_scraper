import * as codepipeline from 'aws-cdk-lib/aws-codepipeline';
import * as codepipeline_actions from 'aws-cdk-lib/aws-codepipeline-actions';
import * as secretsmanager from 'aws-cdk-lib/aws-secretsmanager';
import { Construct } from 'constructs';

export interface SourceStageConstructProps {
  /** The GitHub repository owner. */
  readonly githubOwner: string;
  /** The GitHub repository name. */
  readonly githubRepo: string;
  /** The Secrets Manager secret containing the GitHub personal access token. */
  readonly githubTokenSecret: secretsmanager.ISecret;
  /** The branch to trigger the pipeline from. */
  readonly branch?: string; // Default to 'main'
  /** How the pipeline should be triggered. */
  readonly trigger: codepipeline_actions.GitHubTrigger;
  /** A prefix for the action name to ensure uniqueness if used multiple times. */
  readonly actionNamePrefix: string;
}

/**
 * Construct that creates a GitHub source stage for the pipeline
 * @property sourceAction The GitHub source action
 * @property sourceOutput The output artifact from the source stage
 */
export class SourceStageConstruct extends Construct {
  public sourceAction: codepipeline_actions.GitHubSourceAction;
  public sourceOutput: codepipeline.Artifact;
  private readonly props: SourceStageConstructProps;

  constructor(scope: Construct, id: string, props: SourceStageConstructProps) {
    super(scope, id);
    this.props = props;
    this.createSourceOutput()
      .createSourceAction();
  }

  /**
   * Create the output artifact for the source stage
   * @returns SourceStageConstruct
   */
  private createSourceOutput(): SourceStageConstruct {
    this.sourceOutput = new codepipeline.Artifact(`${this.props.actionNamePrefix}SourceOutput`);
    return this;
  }

  /**
   * Create the GitHub source action
   * @returns SourceStageConstruct
   */
  private createSourceAction(): SourceStageConstruct {
    this.sourceAction = new codepipeline_actions.GitHubSourceAction({
      actionName: `${this.props.actionNamePrefix}_GitHub_Source`,
      owner: this.props.githubOwner,
      repo: this.props.githubRepo,
      oauthToken: this.props.githubTokenSecret.secretValue,
      branch: this.props.branch ?? 'main',
      output: this.sourceOutput,
      trigger: this.props.trigger,
    });
    return this;
  }
}
