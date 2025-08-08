import { Stack, StackProps } from 'aws-cdk-lib';
import { Construct } from 'constructs';
import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import { createScraperTable } from './tables/scraper-table';
import { EnvironmentConfig } from '../../config/environments';

/**
 * ScraperDynamoDBStackProps
 * Properties for the DynamoDB stack
 * @property description Optional stack description
 * @property tags Optional resource tags
 * @property environmentConfig Environment-specific configuration
 */
export interface ScraperDynamoDBStackProps extends StackProps {
    description?: string;
    tags?: { [key: string]: string };
    environmentConfig: EnvironmentConfig;
}

/**
 * ScraperDynamoDBStack
 * Stack that creates all DynamoDB tables for the Scraper application
 * @property scraperTable DynamoDB table for Scraper Agent
 */
export class ScraperDynamoDBStack extends Stack {
    public readonly scraperTable: dynamodb.Table;

    /**
     * ScraperDynamoDBStack
     * @param scope Parent construct
     * @param id Stack identifier
     * @param props Stack properties
     */
    constructor(scope: Construct, id: string, props: ScraperDynamoDBStackProps) {
        super(scope, id, props);

        // Initialize readonly properties
        this.scraperTable = createScraperTable(this, { environmentConfig: props.environmentConfig });

        // Configure tables
        this.configureTables(props);
    }

    /**
     * configureTables
     * Configure any additional table settings or relationships
     * @param props Stack properties
     * @returns ScraperDynamoDBStack
     */
    private configureTables(props: ScraperDynamoDBStackProps): ScraperDynamoDBStack {
        // Future configurations can be added here, such as:
        // - Adding GSIs
        // - Setting up cross-stack references
        // - Configuring auto-scaling
        return this;
    }
}
