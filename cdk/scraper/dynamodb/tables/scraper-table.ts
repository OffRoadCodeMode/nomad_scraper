import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import { RemovalPolicy } from 'aws-cdk-lib';
import { Construct } from 'constructs';
import { EnvironmentConfig } from '../../../config/environments';

export interface CreateScraperTableProps {
  environmentConfig: EnvironmentConfig;
}

export function createScraperTable(scope: Construct, props: CreateScraperTableProps): dynamodb.Table {
  // Determine environment
  const stackName = props.environmentConfig.stackNamePrefix;
  const isProd = stackName.includes('prod');
  
  const scraperTable = new dynamodb.Table(scope, 'ScraperScraperTable', {
    tableName: props.environmentConfig.apps.scraper.environmentVariables.DYNAMODB_TABLE_NAME,
    partitionKey: { name: 'external_job_id', type: dynamodb.AttributeType.STRING },
    sortKey: { name: 'scrape_type_batch_number', type: dynamodb.AttributeType.STRING },
    billingMode: dynamodb.BillingMode.PAY_PER_REQUEST,
    removalPolicy: isProd ? RemovalPolicy.RETAIN : RemovalPolicy.DESTROY,
    encryption: dynamodb.TableEncryption.AWS_MANAGED,
  });

  // scraperTable.autoScaleReadCapacity({
  //   minCapacity: 1,
  //   maxCapacity: 20
  // }).scaleOnUtilization({
  //   targetUtilizationPercent: 70
  // });

  // scraperTable.autoScaleWriteCapacity({
  //   minCapacity: 1,
  //   maxCapacity: 20
  // }).scaleOnUtilization({
  //   targetUtilizationPercent: 70
  // });

  return scraperTable;
}
