#!/bin/bash

# Scraper CDK Destroy Script
# This script destroys all Scraper stacks and secrets for the specified environment
# Usage: ./run/destroy.sh [environment]
# Default environment: dev

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default environment
ENVIRONMENT=${1:-dev}

echo -e "${RED}⚠️  DESTRUCTIVE OPERATION WARNING ⚠️${NC}"
echo -e "${RED}=====================================${NC}"
echo -e "${YELLOW}This will permanently destroy ALL Scraper resources for environment: ${ENVIRONMENT}${NC}"
echo -e "${YELLOW}Including:${NC}"
echo -e "${YELLOW}  - All CloudFormation stacks${NC}"
echo -e "${YELLOW}  - DynamoDB tables and data${NC}"
echo -e "${YELLOW}  - S3 buckets and content${NC}"
echo -e "${YELLOW}  - Lambda functions${NC}"
echo -e "${YELLOW}  - ECR repositories and images${NC}"
echo -e "${YELLOW}  - AWS Secrets Manager secrets${NC}"
echo -e "${YELLOW}  - CodePipelines and CodeBuild projects${NC}"
echo ""
read -p "Are you sure you want to continue? Type 'yes' to confirm: " -r
if [[ ! $REPLY =~ ^yes$ ]]; then
    echo -e "${BLUE}Operation cancelled.${NC}"
    exit 0
fi

echo ""
echo -e "${BLUE}Starting Scraper CDK Destruction for environment: ${ENVIRONMENT}${NC}"
echo "======================================================"

# Function to check if a secret exists
check_secret_exists() {
    local secret_name=$1
    aws secretsmanager describe-secret --secret-id "$secret_name" >/dev/null 2>&1
}

# Function to delete a secret if it exists
delete_secret_if_exists() {
    local secret_name=$1
    
    if check_secret_exists "$secret_name"; then
        echo -e "${BLUE}Deleting secret '$secret_name'...${NC}"
        aws secretsmanager delete-secret \
            --secret-id "$secret_name" \
            --force-delete-without-recovery >/dev/null 2>&1
        echo -e "${GREEN}✓ Secret '$secret_name' deleted${NC}"
    else
        echo -e "${YELLOW}⚠ Secret '$secret_name' does not exist${NC}"
    fi
}

# Function to load environment variables from .env file
load_env_vars() {
    echo -e "${BLUE}Loading environment variables from .env file...${NC}"
    if [ -f .env ]; then
        export $(grep -v '^#' .env | xargs)
        echo -e "${GREEN}✓ Environment variables loaded${NC}"
    else
        echo -e "${YELLOW}⚠ No .env file found, using defaults${NC}"
    fi
}

# Function to get stack names for the environment
get_stack_names() {
    if [ "$ENVIRONMENT" = "dev" ] || [ "$ENVIRONMENT" = "development" ]; then
        STACK_NAMES=(
            "Scraper-Pipeline-dev"
            "Scraper-Lambda-dev"
            "Scraper-S3-dev"
            "Scraper-DynamoDB-dev"
            "Scraper-EcrInitialBuild-dev"
            "Scraper-LambdaEcr"
        )
    elif [ "$ENVIRONMENT" = "staging" ]; then
        STACK_NAMES=(
            "Scraper-Pipeline-staging"
            "Scraper-Lambda-staging"
            "Scraper-S3-staging"
            "Scraper-DynamoDB-staging"
            "Scraper-EcrInitialBuild-staging"
            "Scraper-LambdaEcr"
        )
    elif [ "$ENVIRONMENT" = "prod" ] || [ "$ENVIRONMENT" = "production" ]; then
        STACK_NAMES=(
            "Scraper-Pipeline-prod"
            "Scraper-Lambda-prod"
            "Scraper-S3-prod"
            "Scraper-DynamoDB-prod"
            "Scraper-EcrInitialBuild-prod"
            "Scraper-LambdaEcr"
        )
    else
        echo -e "${RED}Unsupported environment: $ENVIRONMENT${NC}"
        echo -e "${YELLOW}Supported environments: dev, staging, prod${NC}"
        exit 1
    fi
}

# Function to destroy all stacks
destroy_all_stacks() {
    echo -e "${BLUE}Destroying all Scraper stacks...${NC}"
    
    get_stack_names
    
    # Destroy stacks in reverse dependency order
    for stack_name in "${STACK_NAMES[@]}"; do
        echo -e "${BLUE}Checking stack: $stack_name${NC}"
        
        # Check if stack exists
        if aws cloudformation describe-stacks --stack-name "$stack_name" >/dev/null 2>&1; then
            echo -e "${BLUE}Destroying stack: $stack_name${NC}"
            aws cloudformation delete-stack --stack-name "$stack_name"
            
            echo -e "${YELLOW}Waiting for stack deletion to complete: $stack_name${NC}"
            aws cloudformation wait stack-delete-complete --stack-name "$stack_name" || {
                echo -e "${YELLOW}⚠ Stack deletion may have failed or timed out: $stack_name${NC}"
                echo -e "${YELLOW}  Check AWS Console for details${NC}"
            }
            echo -e "${GREEN}✓ Stack destroyed: $stack_name${NC}"
        else
            echo -e "${YELLOW}⚠ Stack does not exist: $stack_name${NC}"
        fi
    done
    
    echo -e "${GREEN}✓ All stacks destruction initiated${NC}"
}

# Function to delete AWS secrets
delete_aws_secrets() {
    echo -e "${BLUE}Deleting AWS Secrets Manager secrets...${NC}"
    
    # Default secret names (can be overridden by environment variables)
    GITHUB_OWNER_SECRET_NAME=${GITHUB_OWNER_SECRET_NAME:-"scraper/app/github/owner"}
    GITHUB_TOKEN_SECRET_NAME=${GITHUB_TOKEN_SECRET_NAME:-"scraper/app/github/token"}
    DOCKERHUB_USERNAME_SECRET_NAME=${DOCKERHUB_USERNAME_SECRET_NAME:-"scraper/dockerhub/username"}
    DOCKERHUB_PASSWORD_SECRET_NAME=${DOCKERHUB_PASSWORD_SECRET_NAME:-"scraper/dockerhub/password"}
    
    delete_secret_if_exists "$GITHUB_OWNER_SECRET_NAME"
    delete_secret_if_exists "$GITHUB_TOKEN_SECRET_NAME"
    delete_secret_if_exists "$DOCKERHUB_USERNAME_SECRET_NAME"
    delete_secret_if_exists "$DOCKERHUB_PASSWORD_SECRET_NAME"
    
    echo -e "${GREEN}✓ Secrets cleanup completed${NC}"
}

# Function to clean up ECR repositories (force delete images)
cleanup_ecr_repositories() {
    echo -e "${BLUE}Cleaning up ECR repositories...${NC}"
    
    # List of ECR repositories to clean
    ECR_REPOS=("scraper")
    
    for repo in "${ECR_REPOS[@]}"; do
        if aws ecr describe-repositories --repository-names "$repo" >/dev/null 2>&1; then
            echo -e "${BLUE}Deleting all images in ECR repository: $repo${NC}"
            
            # Get all image tags and delete them
            IMAGE_TAGS=$(aws ecr list-images --repository-name "$repo" --query 'imageIds[].imageTag' --output text 2>/dev/null || echo "")
            
            if [ -n "$IMAGE_TAGS" ] && [ "$IMAGE_TAGS" != "None" ]; then
                echo -e "${BLUE}Found images with tags: $IMAGE_TAGS${NC}"
                aws ecr batch-delete-image --repository-name "$repo" --image-ids imageTag="$IMAGE_TAGS" >/dev/null 2>&1 || true
            fi
            
            # Delete untagged images
            UNTAGGED_IMAGES=$(aws ecr list-images --repository-name "$repo" --filter tagStatus=UNTAGGED --query 'imageIds' --output json 2>/dev/null || echo "[]")
            if [ "$UNTAGGED_IMAGES" != "[]" ] && [ -n "$UNTAGGED_IMAGES" ]; then
                echo -e "${BLUE}Deleting untagged images${NC}"
                aws ecr batch-delete-image --repository-name "$repo" --image-ids "$UNTAGGED_IMAGES" >/dev/null 2>&1 || true
            fi
            
            echo -e "${GREEN}✓ ECR repository cleaned: $repo${NC}"
        else
            echo -e "${YELLOW}⚠ ECR repository does not exist: $repo${NC}"
        fi
    done
}

# Function to show destruction summary
show_destruction_summary() {
    echo ""
    echo "======================================================"
    echo -e "${GREEN}Destruction completed!${NC}"
    echo "======================================================"
    echo -e "${BLUE}Environment:${NC} $ENVIRONMENT"
    echo -e "${BLUE}Region:${NC} $(aws configure get region)"
    echo ""
    echo -e "${GREEN}Resources destroyed:${NC}"
    echo "  • All CloudFormation stacks"
    echo "  • AWS Secrets Manager secrets"
    echo "  • ECR repository images"
    echo ""
    echo -e "${YELLOW}Note:${NC}"
    echo "  • Some resources may take additional time to fully delete"
    echo "  • Check AWS Console to verify all resources are removed"
    echo "  • Billing may continue briefly for resources in deletion"
    echo ""
    echo -e "${BLUE}To redeploy, run:${NC}"
    echo "   ./run/deploy.sh $ENVIRONMENT"
    echo ""
}

# Main destruction flow
main() {
    load_env_vars
    cleanup_ecr_repositories
    destroy_all_stacks
    delete_aws_secrets
    show_destruction_summary
}

# Error handling
trap 'echo -e "${RED} Destruction failed. Check the error messages above.${NC}"' ERR

# Run main function
main

echo -e "${GREEN} Scraper destruction process completed for environment: $ENVIRONMENT${NC}"
