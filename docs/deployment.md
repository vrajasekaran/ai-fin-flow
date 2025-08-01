# FinFlow AI Agents Deployment Guide

This guide covers deploying the FinFlow AI Agents application in various environments, from local development to production.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development](#local-development)
3. [Docker Deployment](#docker-deployment)
4. [Production Deployment](#production-deployment)
5. [Cloud Deployment](#cloud-deployment)
6. [Monitoring and Observability](#monitoring-and-observability)
7. [Troubleshooting](#troubleshooting)

## Prerequisites

### Required API Keys

Before deploying, ensure you have the following API keys:

```bash
# OpenAI API (Required)
OPENAI_API_KEY=your_openai_api_key

# Financial Data APIs (Required)
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key
FRED_API_KEY=your_fred_api_key

# Optional APIs
ANTHROPIC_API_KEY=your_anthropic_key
YAHOO_FINANCE_API_KEY=your_yahoo_key

# AWS Configuration (Optional)
AWS_ACCESS_KEY_ID=your_aws_key
AWS_SECRET_ACCESS_KEY=your_aws_secret
AWS_REGION=us-east-1

# Security
SECRET_KEY=your_secret_key_for_jwt
```

### System Requirements

- Python 3.11+
- Docker and Docker Compose (for containerized deployment)
- 4GB+ RAM
- 10GB+ disk space
- Internet connection for API calls

## Local Development

### Option 1: Direct Python Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/finance-gpt-agents.git
cd finance-gpt-agents

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys

# Run the application
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

### Option 2: Docker Development

```bash
# Build and run with Docker Compose
docker-compose up --build

# Or run specific services
docker-compose up finance-gpt-api redis mlflow
```

## Docker Deployment

### Development Environment

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f finance-gpt-api

# Stop services
docker-compose down
```

### Production Environment

```bash
# Start production services
docker-compose --profile production up -d

# Scale the API service
docker-compose up -d --scale finance-gpt-api=3
```

## Production Deployment

### Using Docker Compose

1. **Create production environment file:**

```bash
# .env.production
OPENAI_API_KEY=your_production_openai_key
ALPHA_VANTAGE_API_KEY=your_production_alpha_vantage_key
FRED_API_KEY=your_production_fred_key
SECRET_KEY=your_production_secret_key
DATABASE_URL=postgresql://user:password@postgres:5432/finance_gpt
REDIS_URL=redis://redis:6379
MLFLOW_TRACKING_URI=http://mlflow:5000
ENABLE_OPENTELEMETRY=true
OTEL_ENDPOINT=http://jaeger:4317
```

2. **Deploy with production profile:**

```bash
docker-compose --profile production -f docker-compose.yml --env-file .env.production up -d
```

### Using Kubernetes

1. **Create Kubernetes manifests:**

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: finance-gpt-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: finance-gpt-api
  template:
    metadata:
      labels:
        app: finance-gpt-api
    spec:
      containers:
      - name: finance-gpt-api
        image: finance-gpt-agents:latest
        ports:
        - containerPort: 8000
        env:
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: finance-gpt-secrets
              key: openai-api-key
        - name: ALPHA_VANTAGE_API_KEY
          valueFrom:
            secretKeyRef:
              name: finance-gpt-secrets
              key: alpha-vantage-api-key
        resources:
          requests:
            memory: "512Mi"
            cpu: "250m"
          limits:
            memory: "1Gi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
```

2. **Apply the manifests:**

```bash
kubectl apply -f k8s/
```

## Cloud Deployment

### AWS Deployment

#### Using ECS/Fargate

1. **Create ECS Task Definition:**

```json
{
  "family": "finance-gpt-agents",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "finance-gpt-api",
      "image": "your-account.dkr.ecr.region.amazonaws.com/finance-gpt-agents:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "OPENAI_API_KEY",
          "value": "your-openai-key"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/finance-gpt-agents",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

2. **Deploy to ECS:**

```bash
# Create ECR repository
aws ecr create-repository --repository-name finance-gpt-agents

# Build and push image
docker build -t finance-gpt-agents .
docker tag finance-gpt-agents:latest your-account.dkr.ecr.region.amazonaws.com/finance-gpt-agents:latest
aws ecr get-login-password --region region | docker login --username AWS --password-stdin your-account.dkr.ecr.region.amazonaws.com
docker push your-account.dkr.ecr.region.amazonaws.com/finance-gpt-agents:latest

# Create ECS service
aws ecs create-service --cluster your-cluster --service-name finance-gpt-agents --task-definition finance-gpt-agents --desired-count 2
```

#### Using AWS App Runner

```bash
# Deploy with AWS App Runner
aws apprunner create-service \
  --service-name finance-gpt-agents \
  --source-configuration '{
    "RepositoryUrl": "https://github.com/yourusername/finance-gpt-agents",
    "SourceCodeVersion": {
      "Type": "BRANCH",
      "Value": "main"
    }
  }' \
  --instance-configuration '{
    "Cpu": "1 vCPU",
    "Memory": "2 GB"
  }'
```

### Google Cloud Deployment

#### Using Cloud Run

```bash
# Build and deploy to Cloud Run
gcloud builds submit --tag gcr.io/PROJECT_ID/finance-gpt-agents
gcloud run deploy finance-gpt-agents \
  --image gcr.io/PROJECT_ID/finance-gpt-agents \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars OPENAI_API_KEY=your-key
```

### Azure Deployment

#### Using Azure Container Instances

```bash
# Build and push to Azure Container Registry
az acr build --registry yourregistry --image finance-gpt-agents .

# Deploy to Container Instances
az container create \
  --resource-group your-rg \
  --name finance-gpt-agents \
  --image yourregistry.azurecr.io/finance-gpt-agents:latest \
  --dns-name-label finance-gpt-agents \
  --ports 8000 \
  --environment-variables OPENAI_API_KEY=your-key
```

## Monitoring and Observability

### Health Checks

The application includes built-in health checks:

```bash
# Check application health
curl http://localhost:8000/health

# Check agent status
curl http://localhost:8000/api/v1/agents/status
```

### Logging

Configure logging levels in your environment:

```bash
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR
LOG_FILE=./logs/finance_gpt.log
```

### Metrics and Tracing

The application supports OpenTelemetry for observability:

```bash
# Enable OpenTelemetry
ENABLE_OPENTELEMETRY=true
OTEL_ENDPOINT=http://jaeger:4317

# Access Jaeger UI
# http://localhost:16686
```

### MLflow Experiment Tracking

Access MLflow UI for experiment tracking:

```bash
# Access MLflow UI
# http://localhost:5000
```

## Troubleshooting

### Common Issues

1. **API Key Issues:**
   ```bash
   # Check if API keys are set
   echo $OPENAI_API_KEY
   echo $ALPHA_VANTAGE_API_KEY
   ```

2. **Port Conflicts:**
   ```bash
   # Check if port 8000 is in use
   lsof -i :8000
   # Use different port
   uvicorn api.main:app --port 8001
   ```

3. **Memory Issues:**
   ```bash
   # Increase Docker memory
   docker-compose up -d --scale finance-gpt-api=1
   ```

4. **Database Connection Issues:**
   ```bash
   # Check database connectivity
   docker-compose logs postgres
   ```

### Performance Optimization

1. **Caching:**
   - Enable Redis caching
   - Use ChromaDB for vector storage
   - Implement result caching

2. **Scaling:**
   ```bash
   # Scale horizontally
   docker-compose up -d --scale finance-gpt-api=3
   
   # Use load balancer
   docker-compose --profile production up -d
   ```

3. **Resource Limits:**
   ```yaml
   # In docker-compose.yml
   deploy:
     resources:
       limits:
         memory: 1G
         cpus: '0.5'
       reservations:
         memory: 512M
         cpus: '0.25'
   ```

### Security Considerations

1. **API Key Management:**
   - Use environment variables
   - Rotate keys regularly
   - Use AWS Secrets Manager or similar

2. **Network Security:**
   - Use HTTPS in production
   - Implement API rate limiting
   - Use VPC for cloud deployments

3. **Data Protection:**
   - Encrypt data at rest
   - Use secure database connections
   - Implement audit logging

## Next Steps

After deployment:

1. **Test the API:**
   ```bash
   curl -X POST "http://localhost:8000/api/v1/analyze" \
     -H "Content-Type: application/json" \
     -d '{"symbol": "AAPL", "analysis_type": "comprehensive"}'
   ```

2. **Monitor Performance:**
   - Set up alerts for errors
   - Monitor API response times
   - Track resource usage

3. **Scale as Needed:**
   - Monitor usage patterns
   - Scale horizontally for high traffic
   - Optimize agent performance

For more information, see the [API Documentation](api.md) and [Architecture Guide](architecture.md). 