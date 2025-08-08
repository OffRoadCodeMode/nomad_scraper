#!/bin/bash

# Scraper CDK Deployment Script
# This script handles both initial deployment and re-deployments
# It will create AWS secrets only if they don't already exist

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default environment
ENVIRONMENT=${1:-dev}

echo -e "${BLUE} Starting Scraper CDK Deployment for environment: ${ENVIRONMENT}${NC}"
echo "======================================================"

# Function to check if a secret exists
check_secret_exists() {
    local secret_name=$1
    aws secretsmanager describe-secret --secret-id "$secret_name" >/dev/null 2>&1
}

# Function to create a secret if it doesn't exist
create_secret_if_not_exists() {
    local secret_name=$1
    local secret_description=$2
    local env_var_name=$3
    
    if check_secret_exists "$secret_name"; then
        echo -e "${GREEN}✓ Secret '$secret_name' already exists${NC}"
    else
        echo -e "${YELLOW}⚠ Secret '$secret_name' does not exist${NC}"
        
        # Check if environment variable is set
        if [ -z "${!env_var_name}" ]; then
            echo -e "${RED} Environment variable $env_var_name is not set${NC}"
            echo -e "${YELLOW}Please set $env_var_name in your .env file or environment${NC}"
            exit 1
        fi
        
        echo -e "${BLUE} Creating secret '$secret_name'...${NC}"
        aws secretsmanager create-secret \
            --name "$secret_name" \
            --description "$secret_description" \
            --secret-string "${!env_var_name}" >/dev/null
        echo -e "${GREEN}✓ Secret '$secret_name' created successfully${NC}"
    fi
}

# Function to check if CDK is bootstrapped
check_cdk_bootstrap() {
    echo -e "${BLUE} Checking CDK bootstrap status...${NC}"
    
    # Try to list stacks to see if CDK is bootstrapped
    if aws cloudformation describe-stacks --stack-name CDKToolkit >/dev/null 2>&1; then
        echo -e "${GREEN}✓ CDK is already bootstrapped${NC}"
    else
        echo -e "${YELLOW}⚠ CDK is not bootstrapped${NC}"
        echo -e "${BLUE} Bootstrapping CDK...${NC}"
        cdk bootstrap
        echo -e "${GREEN}✓ CDK bootstrap completed${NC}"
    fi
}

# Function to load environment variables from .env file
load_env_vars() {
    if [ -f ".env" ]; then
        echo -e "${BLUE} Loading environment variables from .env file...${NC}"
        export $(grep -v '^#' .env | xargs)
        echo -e "${GREEN}✓ Environment variables loaded${NC}"
    else
        echo -e "${YELLOW}⚠ No .env file found. Using system environment variables.${NC}"
    fi
}

# Function to install dependencies
install_dependencies() {
    echo -e "${BLUE} Installing CDK dependencies...${NC}"
    if [ ! -d "node_modules" ]; then
        npm install
        echo -e "${GREEN}✓ Dependencies installed${NC}"
    else
        echo -e "${GREEN}✓ Dependencies already installed${NC}"
    fi
}

# Function to build TypeScript
build_typescript() {
    echo -e "${BLUE} Building TypeScript...${NC}"
    npm run build
    echo -e "${GREEN}✓ TypeScript build completed${NC}"
}

# Function to create AWS secrets
create_aws_secrets() {
    echo -e "${BLUE} Setting up AWS Secrets Manager secrets...${NC}"
    
    create_secret_if_not_exists \
        "$GITHUB_OWNER_SECRET_NAME" \
        "GitHub owner/organization name for Scraper app" \
        "GITHUB_OWNER"
    
    create_secret_if_not_exists \
        "$GITHUB_TOKEN_SECRET_NAME" \
        "GitHub personal access token for Scraper app" \
        "GITHUB_TOKEN"
    
    create_secret_if_not_exists \
        "$DOCKERHUB_USERNAME_SECRET_NAME" \
        "Docker Hub username for Scraper app" \
        "DOCKER_HUB_USERNAME"
    
    create_secret_if_not_exists \
        "$DOCKERHUB_PASSWORD_SECRET_NAME" \
        "Docker Hub password/token for Scraper app" \
        "DOCKER_HUB_PASSWORD"
    
    echo -e "${GREEN}✓ All secrets are ready${NC}"
}

# Function to deploy ECR repository (only for dev environment)
deploy_ecr_repository() {
    if [ "$ENVIRONMENT" = "dev" ]; then
        echo -e "${BLUE} Deploying ECR repository...${NC}"
        cdk deploy Scraper-LambdaEcr --context environment=$ENVIRONMENT --require-approval never
        echo -e "${GREEN}✓ ECR repository deployed${NC}"
    else
        echo -e "${YELLOW}⚠ Skipping ECR repository deployment (only needed for dev environment)${NC}"
    fi
}

# Function to deploy initial build pipeline
deploy_initial_build_pipeline() {
    echo -e "${BLUE} Deploying initial build pipeline...${NC}"
    cdk deploy Scraper-EcrInitialBuild-$ENVIRONMENT --context environment=$ENVIRONMENT --require-approval never
    echo -e "${GREEN}✓ Initial build pipeline deployed${NC}"
}

# Function to check if initial image exists in ECR
check_initial_image() {
    echo -e "${BLUE} Checking if initial Docker image exists in ECR...${NC}"
    
    local repo_name="Scraper-lambda"
    local image_tag="$ENVIRONMENT"
    
    if aws ecr describe-images --repository-name "$repo_name" --image-ids imageTag="$image_tag" >/dev/null 2>&1; then
        echo -e "${GREEN}✓ Initial image with tag '$image_tag' exists in ECR${NC}"
        return 0
    else
        echo -e "${YELLOW}⚠ Initial image with tag '$image_tag' not found in ECR${NC}"
        return 1
    fi
}

# Function to trigger initial build
trigger_initial_build() {
    if ! check_initial_image; then
        echo -e "${BLUE} Triggering initial build pipeline...${NC}"
        
        local pipeline_name="Scraper-InitialBuild-Pipeline-$ENVIRONMENT"
        
        echo -e "${YELLOW} Starting pipeline execution for: $pipeline_name${NC}"
        
        # Start pipeline execution
        local execution_id=$(aws codepipeline start-pipeline-execution \
            --name "$pipeline_name" \
            --query 'pipelineExecutionId' \
            --output text)
        
        echo -e "${BLUE}⏳ Pipeline execution started with ID: $execution_id${NC}"
        echo -e "${BLUE}⏳ Waiting for initial build to complete...${NC}"
        
        # Wait for pipeline to complete
        while true; do
            local status=$(aws codepipeline get-pipeline-execution \
                --pipeline-name "$pipeline_name" \
                --pipeline-execution-id "$execution_id" \
                --query 'pipelineExecution.status' \
                --output text)
            
            case $status in
                "Succeeded")
                    echo -e "${GREEN}✓ Initial build completed successfully${NC}"
                    break
                    ;;
                "Failed")
                    echo -e "${RED}❌ Initial build failed${NC}"
                    exit 1
                    ;;
                "InProgress")
                    echo -e "${BLUE} Build in progress...${NC}"
                    sleep 30
                    ;;
                *)
                    echo -e "${YELLOW}⚠ Unknown status: $status${NC}"
                    sleep 30
                    ;;
            esac
        done
    else
        echo -e "${GREEN}✓ Initial image already exists, skipping build${NC}"
    fi
}

# Function to deploy all remaining stacks
deploy_all_stacks() {
    echo -e "${BLUE} Deploying all application stacks...${NC}"
    cdk deploy --all --context environment=$ENVIRONMENT --require-approval never
    echo -e "${GREEN}✓ All stacks deployed successfully${NC}"
}

# Function to show deployment summary
show_deployment_summary() {
    echo ""
    echo "======================================================"
    echo -e "${GREEN} Deployment completed successfully!${NC}"
    echo "======================================================"
    echo -e "${BLUE}Environment:${NC} $ENVIRONMENT"
    echo -e "${BLUE}Region:${NC} $(aws configure get region)"
    echo ""
    echo -e "${YELLOW} Next steps:${NC}"
    echo "1. Check AWS Console for deployed resources"
    echo "2. Monitor CloudWatch logs for Lambda function"
    echo "3. Test your scraper application"
    echo ""
    echo -e "${BLUE} To re-deploy after changes, simply run this script again:${NC}"
    echo "   ./run/deploy.sh $ENVIRONMENT"
    echo ""
}

# Main deployment flow
main() {
    echo -e "${BLUE}🔧 Starting deployment process...${NC}"
    
    # Change to CDK directory
    cd "$(dirname "$0")/.."
    
    # Load environment variables
    load_env_vars
    
    # Install dependencies and build
    install_dependencies
    build_typescript
    
    # Check CDK bootstrap
    check_cdk_bootstrap
    
    # Create AWS secrets
    create_aws_secrets
    
    # Deploy infrastructure in order
    deploy_ecr_repository
    deploy_initial_build_pipeline
    trigger_initial_build
    deploy_all_stacks
    
    # Show summary
    show_deployment_summary
}

# Error handling
trap 'echo -e "${RED} Deployment failed. Check the error messages above.${NC}"' ERR

# Run main function
main "$@"