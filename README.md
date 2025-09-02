# Docker Agent API

A Python Flask-based Docker remote management agent that lets you build images, run containers, manage Docker Compose stacks, and watch Dockerfiles for changes — all through a simple HTTP API.

## Features

- Build Docker images asynchronously using a queue
- Check build status (queued, running, success, failed)
- View build logs for each build
- Run, stop, and restart containers
- List running containers and available images
- Run Docker Compose stacks (up with build, detach mode)
- Auto-rebuild when Dockerfiles are modified
- Secure API with an API key

## Requirements

- Python 3.9+
- Docker
- Docker Compose
- Python packages:
  ```bash
  pip install flask watchdog
  ```

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/Danny26y/docker-agent.git
   cd docker-agent
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   (Or install flask and watchdog manually.)

## Usage

1. Start the agent:
   ```bash
   python agent.py
   ```

2. The API will be available at `http://localhost:5000`

### API Authentication

Include the header in every request:
```
X-API-Key: Secret@123
```

## Endpoints

### 1. Build Image
**POST** `/build`

**Body:**
```json
{
    "path": "./my-app",
    "tag": "my-image:latest"
}
```

**Response:**
```json
{
    "id": "1693672945",
    "status": "queued"
}
```

### 2. Check Build Status
**GET** `/status/<build_id>`

### 3. Get Build Logs
**GET** `/logs/<build_id>`

### 4. Run Container
**POST** `/run`

**Body:**
```json
{
    "tag": "my-image:latest",
    "name": "my-container"
}
```

### 5. Stop Container
**POST** `/stop`

**Body:**
```json
{
    "name": "my-container"
}
```

### 6. Restart Container
**POST** `/restart`

**Body:**
```json
{
    "name": "my-container"
}
```

### 7. List Containers
**GET** `/containers`

### 8. List Images
**GET** `/images`

### 9. Run Docker Compose
**POST** `/compose`

**Body:**
```json
{
    "path": "./my-app"
}
```
(Runs `docker-compose -f ./my-app/docker-compose.yml up --build -d`)

## Auto Rebuild

- Watches Dockerfiles in your project folder
- Automatically triggers a build when a Dockerfile is modified

## cURL Examples

Replace `<BUILD_ID>` and `<API_KEY>` with the actual values.

### 1. Build an image
```bash
curl -X POST http://localhost:5000/build \
-H "Content-Type: application/json" \
-H "X-API-Key: Secret@123" \
-d '{"path":"./my-app","tag":"my-image:latest"}'
```

### 2. Check build status
```bash
curl -X GET http://localhost:5000/status/<BUILD_ID> \
-H "X-API-Key: Secret@123"
```

### 3. Get build logs
```bash
curl -X GET http://localhost:5000/logs/<BUILD_ID> \
-H "X-API-Key: Secret@123"
```

### 4. Run a container
```bash
curl -X POST http://localhost:5000/run \
-H "Content-Type: application/json" \
-H "X-API-Key: Secret@123" \
-d '{"tag":"my-image:latest","name":"my-container"}'
```

### 5. Stop a container
```bash
curl -X POST http://localhost:5000/stop \
-H "Content-Type: application/json" \
-H "X-API-Key: Secret@123" \
-d '{"name":"my-container"}'
```

### 6. List running containers
```bash
curl -X GET http://localhost:5000/containers \
-H "X-API-Key: Secret@123"
```

### 7. List images
```bash
curl -X GET http://localhost:5000/images \
-H "X-API-Key: Secret@123"
```

## Notes

- Builds are queued to avoid simultaneous Docker builds
- All build logs are stored in memory; restart clears logs
- API key is hardcoded (`Secret@123`) for now — replace in production

## License

MIT License