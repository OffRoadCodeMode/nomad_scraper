import { Environment } from './environments';

/**
 * Stack type constants for Scraper application
 */
export const StackType = {
    SCRAPER_ECR: 'LambdaEcr',
    SCRAPER_ECR_INITIAL_BUILD: 'EcrInitialBuild',
    SCRAPER_LAMBDA: 'Lambda',
    SCRAPER_PIPELINE: 'Pipeline',
    SCRAPER_DYNAMODB: 'DynamoDB',
    SCRAPER_S3: 'S3',
    SCRAPER_SQS: 'SQS'
} as const;

/**
 * StackNameGenerator
 * Utility class for generating consistent stack names across the application
 */
export class StackNameGenerator {
    private readonly prefix: string = 'Scraper';

    /**
     * generate
     * Generates a stack name based on the stack type and environment
     * @param stackType Type of the stack from StackType
     * @param environment Deployment environment
     * @returns Formatted stack name
     */
    public generate(stackType: string, environment: Environment): string {
        // ECR repository is shared across environments
        if (stackType === StackType.SCRAPER_ECR) {
            return `${this.prefix}-${stackType}`;
        }
        return `${this.prefix}-${stackType}-${environment}`;
    }
}

// Export a singleton instance for convenience
export const stackNames = new StackNameGenerator();
