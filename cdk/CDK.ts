#!/usr/bin/env node
import 'source-map-support/register';
import * as dotenv from 'dotenv';
import { Environment, environments } from './config/environments';
import * as cdk from 'aws-cdk-lib';
import ScraperStack from './scraper/scraper';

/**
 * ScraperCDK
 * Main CDK application class that sets up all stacks
 * @property app CDK App instance
 * @property environment Current deployment environment
 * @property environmentConfig Environment-specific configuration
 * @property scraperStack Scraper application stack
 */
class ScraperCDK {
    private readonly app: cdk.App;
    private readonly environment: Environment;
    private readonly environmentConfig: any;
    public scraperStack: ScraperStack;

    /**
     * ScraperCDK
     * Initializes the CDK application and creates all stacks
     */
    constructor() {
        // Load environment variables
        dotenv.config();
        
        this.app = new cdk.App();
        this.environment = this.resolveEnvironment();
        this.environmentConfig = environments[this.environment];

        this.createStacks()
            .synthesize();
    }

    /**
     * resolveEnvironment
     * Determines the deployment environment from context or defaults to dev
     * @returns Environment
     */
    private resolveEnvironment(): Environment {
        const rawEnvironment = this.app.node.tryGetContext('environment') || 'dev';
        
        if (!Object.values(Environment).includes(rawEnvironment as Environment)) {
            throw new Error(
                `Invalid environment '${rawEnvironment}'. Must be one of: ${Object.values(Environment).join(', ')}`
            );
        }

        return rawEnvironment as Environment;
    }

    /**
     * createStacks
     * Creates all application stacks in the correct order
     * @returns ScraperCDK
     */
    private createStacks(): ScraperCDK {
        this.scraperStack = new ScraperStack(this.app, this.environment, this.environmentConfig);
        return this;
    }

    /**
     * synthesize
     * Synthesizes the CloudFormation template
     * @returns ScraperCDK
     */
    private synthesize(): ScraperCDK {
        this.app.synth();
        return this;
    }
}

// Initialize the CDK application
new ScraperCDK();
