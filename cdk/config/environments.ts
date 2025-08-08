export enum Environment {
  PROD = 'prod',
  STAGING = 'staging',
  DEV = 'dev'
}

export interface EnvironmentConfig {
  readonly stackNamePrefix: string;
  readonly region: string;
  readonly tags: Record<string, string>;
  readonly secrets: {
    readonly github: {
      readonly ownerSecretName: string;
      readonly tokenSecretName: string;
    };
    readonly dockerhub?: {
      readonly usernameSecretName: string;
      readonly passwordSecretName: string;
    };
  };
  readonly apps: {
    readonly scraper: {
      readonly github: {
        readonly repo: string;
        readonly branch: string;
      };
      readonly ecr: {
        readonly repositoryName: string;
      };
      readonly lambda: {
        readonly memorySize: number;
        readonly timeout: number;
      };
      readonly environmentVariables: {
        readonly DYNAMODB_TABLE_NAME: string;
        readonly SCRAPES_S3_BUCKET_NAME: string;
      };
    };
  };
}

export const environments: Record<Environment, EnvironmentConfig> = {
  [Environment.PROD]: {
    stackNamePrefix: 'Scraper',
    region: 'eu-west-2',
    secrets: {
      github: {
        ownerSecretName: process.env.GITHUB_OWNER_SECRET_NAME || 'scraper/app/github/owner',
        tokenSecretName: process.env.GITHUB_TOKEN_SECRET_NAME || 'scraper/app/github/token'
      },
      dockerhub: {
        usernameSecretName: process.env.DOCKERHUB_USERNAME_SECRET_NAME || 'scraper/dockerhub/username',
        passwordSecretName: process.env.DOCKERHUB_PASSWORD_SECRET_NAME || 'scraper/dockerhub/password'
      }
    },
    tags: {
      Environment: 'production',
      Project: 'Scraper'
    },
    apps: {
      scraper: {
        github: {
          repo: process.env.GITHUB_REPO || 'scraper_app',
          branch: process.env.PROD_GITHUB_BRANCH || 'main'
        },
        ecr: {
          repositoryName: 'scraper'
        },
        lambda: {
          memorySize: 1769,
          timeout: 15
        },
        environmentVariables: {
          DYNAMODB_TABLE_NAME: process.env.PROD_DYNAMODB_TABLE_NAME || 'scrapes-prod',
          SCRAPES_S3_BUCKET_NAME: process.env.PROD_SCRAPES_S3_BUCKET_NAME || 'scrapes-prod'
        }
      }
    }
  },
  [Environment.STAGING]: {
    stackNamePrefix: 'Scraper',
    region: 'eu-west-2',
    secrets: {
      github: {
        ownerSecretName: process.env.GITHUB_OWNER_SECRET_NAME || 'scraper/app/github/owner',
        tokenSecretName: process.env.GITHUB_TOKEN_SECRET_NAME || 'scraper/app/github/token'
      },
      dockerhub: {
        usernameSecretName: process.env.DOCKERHUB_USERNAME_SECRET_NAME || 'scraper/dockerhub/username',
        passwordSecretName: process.env.DOCKERHUB_PASSWORD_SECRET_NAME || 'scraper/dockerhub/password'
      }
    },
    tags: {
      Environment: 'staging',
      Project: 'Scraper'
    },
    apps: {
      scraper: {
        github: {
          repo: process.env.GITHUB_REPO || 'scraper_app',
          branch: process.env.STAGING_GITHUB_BRANCH || 'staging'
        },
        ecr: {
          repositoryName: 'scraper'
        },
        lambda: {
          memorySize: 1769,
          timeout: 15
        },
        environmentVariables: {
          DYNAMODB_TABLE_NAME: process.env.STAGING_DYNAMODB_TABLE_NAME || 'scrapes-staging',
          SCRAPES_S3_BUCKET_NAME: process.env.STAGING_SCRAPES_S3_BUCKET_NAME || 'scrapes-staging'
        }
      }
    }
  },
  [Environment.DEV]: {
    stackNamePrefix: 'Scraper',
    region: 'eu-west-2',
    secrets: {
      github: {
        ownerSecretName: process.env.GITHUB_OWNER_SECRET_NAME || 'scraper/app/github/owner',
        tokenSecretName: process.env.GITHUB_TOKEN_SECRET_NAME || 'scraper/app/github/token'
      },
      dockerhub: {
        usernameSecretName: process.env.DOCKERHUB_USERNAME_SECRET_NAME || 'scraper/dockerhub/username',
        passwordSecretName: process.env.DOCKERHUB_PASSWORD_SECRET_NAME || 'scraper/dockerhub/password'
      }
    },
    tags: {
      Environment: 'development',
      Project: 'Scraper'
    },
    apps: {
      scraper: {
        github: {
          repo: process.env.GITHUB_REPO || 'scraper_app',
          branch: process.env.DEV_GITHUB_BRANCH || 'dev'
        },
        ecr: {
          repositoryName: 'scraper'
        },
        lambda: {
          memorySize: 1769,
          timeout: 15
        },
        environmentVariables: {
          DYNAMODB_TABLE_NAME: process.env.DEV_DYNAMODB_TABLE_NAME || 'scrapes-dev',
          SCRAPES_S3_BUCKET_NAME: process.env.DEV_SCRAPES_S3_BUCKET_NAME || 'scrapes-dev'
        }
      }
    }
  }
};
