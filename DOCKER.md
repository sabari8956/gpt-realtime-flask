# 🐳 Docker Deployment Guide

Complete guide for running the GPT Realtime Voice Chat application with Docker.

## 📋 Prerequisites

- Docker installed ([Get Docker](https://docs.docker.com/get-docker/))
- Docker Compose installed (included with Docker Desktop)
- Azure OpenAI credentials

## 🚀 Quick Start

### 1. Clone and Setup

```bash
git clone <your-repo-url>
cd AI-realtime-talk
cp env.template .env
# Edit .env with your Azure credentials
```

### 2. Build and Run

**Option A: Docker Compose (Recommended)**
```bash
docker-compose up
```

**Option B: Docker CLI**
```bash
docker build -t realtime-chat .
docker run -p 8080:8080 --env-file .env realtime-chat
```

### 3. Access the Application

Open your browser: http://localhost:8080

## 🔧 Docker Commands

### Building

```bash
# Build the image
docker build -t realtime-chat .

# Build with no cache (clean build)
docker build --no-cache -t realtime-chat .

# Build with custom tag
docker build -t realtime-chat:v1.0.0 .
```

### Running

```bash
# Run in foreground
docker run -p 8080:8080 --env-file .env realtime-chat

# Run in background (detached)
docker run -d -p 8080:8080 --env-file .env --name realtime-chat realtime-chat

# Run with custom port
docker run -p 3000:8080 --env-file .env realtime-chat

# Run with inline environment variables
docker run -p 8080:8080 \
  -e AZURE_OPENAI_ENDPOINT="your-endpoint" \
  -e AZURE_OPENAI_API_KEY="your-key" \
  -e AZURE_OPENAI_DEPLOYMENT_NAME="gpt-realtime-mini" \
  realtime-chat
```

### Managing Containers

```bash
# List running containers
docker ps

# List all containers
docker ps -a

# Stop container
docker stop realtime-chat

# Start stopped container
docker start realtime-chat

# Restart container
docker restart realtime-chat

# Remove container
docker rm realtime-chat

# Remove container forcefully
docker rm -f realtime-chat
```

### Logs and Debugging

```bash
# View logs
docker logs realtime-chat

# Follow logs (live)
docker logs -f realtime-chat

# View last 100 lines
docker logs --tail 100 realtime-chat

# Execute command in running container
docker exec -it realtime-chat /bin/bash

# Check container health
docker inspect --format='{{.State.Health.Status}}' realtime-chat
```

### Image Management

```bash
# List images
docker images

# Remove image
docker rmi realtime-chat

# Remove unused images
docker image prune

# Remove all unused resources
docker system prune -a
```

## 🐳 Docker Compose

### Basic Commands

```bash
# Start services
docker-compose up

# Start in background
docker-compose up -d

# Stop services
docker-compose down

# Restart services
docker-compose restart

# View logs
docker-compose logs -f

# Build and start
docker-compose up --build

# Stop and remove volumes
docker-compose down -v
```

### Configuration

The `docker-compose.yml` includes:
- Automatic restarts
- Health checks
- Environment variable loading
- Network isolation
- Port mapping

## 🔐 Environment Variables

Required variables in `.env`:

```env
AZURE_OPENAI_ENDPOINT=https://your-resource.cognitiveservices.azure.com/openai/realtime?api-version=2024-10-01-preview&deployment=gpt-realtime-mini
AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-realtime-mini
AZURE_OPENAI_API_VERSION=2025-04-01-preview
AZURE_REGION=eastus2
```

## 🏥 Health Checks

The container includes automatic health monitoring:

```bash
# Check health status
docker inspect --format='{{json .State.Health}}' realtime-chat | jq

# Health check endpoint
curl http://localhost:8080/health
```

Health check runs every 30 seconds and checks the `/health` endpoint.

## 📊 Resource Management

### Limit Container Resources

```bash
# Limit memory and CPU
docker run -p 8080:8080 \
  --memory="512m" \
  --cpus="1.0" \
  --env-file .env \
  realtime-chat
```

### Monitor Resources

```bash
# View resource usage
docker stats realtime-chat

# View all containers
docker stats
```

## 🌐 Production Deployment

### Azure Container Registry

```bash
# Create ACR
az acr create --resource-group myResourceGroup \
  --name myregistry --sku Basic

# Login
az acr login --name myregistry

# Tag image
docker tag realtime-chat myregistry.azurecr.io/realtime-chat:latest

# Push to ACR
docker push myregistry.azurecr.io/realtime-chat:latest
```

### Azure Container Instances

```bash
# Deploy container
az container create \
  --resource-group myResourceGroup \
  --name realtime-chat \
  --image myregistry.azurecr.io/realtime-chat:latest \
  --dns-name-label my-realtime-chat \
  --ports 8080 \
  --environment-variables \
    AZURE_OPENAI_ENDPOINT="..." \
  --secure-environment-variables \
    AZURE_OPENAI_API_KEY="..."
```

### Docker Hub

```bash
# Login to Docker Hub
docker login

# Tag image
docker tag realtime-chat yourusername/realtime-chat:latest

# Push to Docker Hub
docker push yourusername/realtime-chat:latest

# Pull and run from Docker Hub
docker pull yourusername/realtime-chat:latest
docker run -p 8080:8080 --env-file .env yourusername/realtime-chat:latest
```

## 🐛 Troubleshooting

### Container Won't Start

```bash
# Check logs
docker logs realtime-chat

# Check if port is in use
lsof -i :8080  # macOS/Linux
netstat -ano | findstr :8080  # Windows

# Run with different port
docker run -p 8081:8080 --env-file .env realtime-chat
```

### Environment Variables Not Loading

```bash
# Verify .env file exists
cat .env

# Check environment variables in container
docker exec realtime-chat env

# Run with explicit variables
docker run -p 8080:8080 \
  -e AZURE_OPENAI_ENDPOINT="..." \
  -e AZURE_OPENAI_API_KEY="..." \
  realtime-chat
```

### Health Check Failing

```bash
# Check health status
docker inspect realtime-chat | grep -A 10 Health

# Test health endpoint manually
docker exec realtime-chat curl http://localhost:8080/health

# Disable health check temporarily
docker run -p 8080:8080 --env-file .env \
  --no-healthcheck realtime-chat
```

### Permission Issues

```bash
# Run as specific user
docker run -p 8080:8080 --env-file .env \
  --user $(id -u):$(id -g) realtime-chat

# Fix file permissions
chmod 644 .env
```

## 🔒 Security Best Practices

1. **Never commit .env files**
   - Added to `.gitignore`
   - Use secrets management in production

2. **Use secure environment variables**
   ```bash
   docker run -p 8080:8080 \
     --env-file .env \
     --read-only \
     --tmpfs /tmp \
     realtime-chat
   ```

3. **Scan images for vulnerabilities**
   ```bash
   docker scan realtime-chat
   ```

4. **Use specific image versions**
   ```dockerfile
   FROM python:3.11.5-slim  # Instead of python:3.11-slim
   ```

5. **Run as non-root user**
   ```dockerfile
   USER nobody
   ```

## 📈 Performance Optimization

### Multi-stage Builds

```dockerfile
# Build stage
FROM python:3.11-slim as builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Runtime stage
FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /root/.local /root/.local
COPY . .
ENV PATH=/root/.local/bin:$PATH
CMD ["python", "app.py"]
```

### Build Cache

```bash
# Use BuildKit for better caching
DOCKER_BUILDKIT=1 docker build -t realtime-chat .
```

### Layer Optimization

- Copy requirements.txt first (changes less frequently)
- Copy application code last (changes more frequently)
- Minimize number of layers

## 📚 Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Azure Container Registry](https://azure.microsoft.com/en-us/services/container-registry/)
- [Azure Container Instances](https://azure.microsoft.com/en-us/services/container-instances/)

## 💡 Tips

- Use `docker-compose` for development
- Use orchestration (Kubernetes, Azure Container Apps) for production
- Monitor container logs regularly
- Set up automated health checks
- Use volume mounts for development hot-reload
- Tag images with version numbers for production

---

Need help? Check the main [README.md](README.md) or open an issue.



