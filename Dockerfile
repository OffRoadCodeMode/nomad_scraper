# Stage 1: Build dependencies including the Lambda Runtime Interface Client
FROM python:3.12 AS build-image

# Define the Lambda function directory
ARG FUNCTION_DIR=/var/task

# Create function directory
RUN mkdir -p ${FUNCTION_DIR}

# Set temporary working directory for installation
WORKDIR /tmp

# Copy requirements and install dependencies into the function directory
COPY requirements.txt .
RUN pip install --target ${FUNCTION_DIR} -r requirements.txt

# Install the AWS Lambda Runtime Interface Client (RIC)
RUN pip install --target ${FUNCTION_DIR} awslambdaric


# Stage 2: Final image using a slim base
FROM python:3.12-slim

# Define the Lambda function directory (again for this stage)
ARG FUNCTION_DIR=/var/task

# Set working directory to function root directory
WORKDIR ${FUNCTION_DIR}

# Copy installed dependencies and RIC from the build stage
COPY --from=build-image ${FUNCTION_DIR} ${FUNCTION_DIR}

# Install Playwright system dependencies and browser
# Using --with-deps here within the slim image
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/playwright
RUN apt-get update && apt-get install -y --no-install-recommends curl wget && \
    python -m playwright install --with-deps chromium && \
    apt-get purge -y --auto-remove curl wget && \
    rm -rf /var/lib/apt/lists/*

# Copy application code from src directory into the function directory
COPY src/ .

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Set the entrypoint to the Lambda Runtime Interface Client
# The CMD will be passed to this entrypoint
ENTRYPOINT [ "/usr/local/bin/python", "-m", "awslambdaric" ]

# Set the CMD to your handler (module.function)
CMD [ "scrape.entrypoints.lambda.lambda_handler" ]