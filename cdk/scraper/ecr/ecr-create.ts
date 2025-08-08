import * as cdk from 'aws-cdk-lib';
import * as ecr from 'aws-cdk-lib/aws-ecr';
import { Construct } from 'constructs';
import { EnvironmentConfig } from '../../config/environments';

/**
 * EcrCreateStackProps
 * Properties for the ECR repository creation stack
 * @property environmentConfig Environment-specific configuration
 */
interface EcrCreateStackProps extends cdk.StackProps {
    environmentConfig: EnvironmentConfig;
}

/**
 * EcrCreateStack
 * Stack that creates a shared ECR repository for Lambda container images
 * @property ecrRepository The created ECR repository
 */
export class EcrCreateStack extends cdk.Stack {
    public ecrRepository: ecr.IRepository;
    private readonly repoName = 'scraper';

    /**
     * EcrCreateStack
     * @param scope Parent construct
     * @param id Stack identifier
     * @param props Stack properties
     */
    constructor(scope: Construct, id: string, props?: EcrCreateStackProps) {
        super(scope, id, props);
        this.createRepo().createOutputs();
    }

    /**
     * createRepo
     * Creates the ECR repository
     * @returns EcrCreateStack
     */
    private createRepo(): EcrCreateStack {
        this.ecrRepository = new ecr.Repository(this, 'ScraperImageRepository', {
            repositoryName: this.repoName,
            removalPolicy: cdk.RemovalPolicy.DESTROY,
            emptyOnDelete: true,
            lifecycleRules: [
                { maxImageCount: 5, description: 'Keep only the last 5 images' },
                { 
                    tagPrefixList: ['latest', 'dev', 'staging', 'prod'], 
                    maxImageAge: cdk.Duration.days(5), 
                    description: 'Expire environment tags after 5 days if unused' 
                },
            ],
        });
        return this;
    }

    /**
     * createOutputs
     * Creates CloudFormation outputs for the stack
     * @returns EcrCreateStack
     */
    private createOutputs(): EcrCreateStack {
        new cdk.CfnOutput(this, 'EcrRepositoryUri', {
            value: this.ecrRepository.repositoryUri,
            description: 'URI of the ECR repository',
            exportName: 'ScraperImageEcrUri',
        });
        return this;
    }
}
