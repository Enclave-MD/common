# EnclaveMD Shared - Documentation

## Purpose

The Shared repository contains common code, protocol definitions, and utilities used across multiple EnclaveMD services, promoting code reuse, consistency, and reducing duplication.

## Role in System

Shared library foundation:
- Provides gRPC protocol buffer definitions for service-to-service communication
- Offers common logging utilities (Python and JavaScript)
- Supplies metrics collection utilities (Prometheus integration)
- Ensures consistent logging format across all services
- Standardizes observability practices

## Why We Need It

Without shared code:
1. **Duplication**: Each service reimplements logging, metrics, etc.
2. **Inconsistency**: Different log formats, metric names across services
3. **Maintenance**: Bug fixes need to be applied in multiple places
4. **Protocol Drift**: gRPC definitions could diverge between services
5. **Onboarding**: New developers need to learn different patterns per service

## Technical Implementation

**Structure:**

### 1. Protocol Buffers (`proto/`)

**File: `redaction.proto`**
- Defines gRPC service contract between Agent Service and Redaction Service
- Ensures type-safe communication
- Used by both Python (Redaction Service) and Python (Agent Service)

**Service Definition:**
```protobuf
service RedactionService {
  rpc RedactDocument(RedactionRequest) returns (RedactionResponse);
}

message RedactionRequest {
  int32 user_id = 1;
  repeated int32 document_ids = 2;
  string original_prompt = 3;
}

message RedactionResponse {
  repeated RedactedDocument documents = 1;
  int32 total_pii_found = 2;
}

message RedactedDocument {
  int32 document_id = 1;
  string filename = 2;
  string redacted_text = 3;
  int32 pii_entities_count = 4;
}
```

**Usage:**
- Run code generation: `python generate_grpc.py`
- Generates: `redaction_pb2.py` and `redaction_pb2_grpc.py`
- Import in services: `from redaction_pb2 import *`

### 2. Python Common Utilities (`python/common/`)

**logger.py** - Structured Logging
```python
from common.logger import logger

# Structured logging with context
logger.info("Document uploaded", 
            user_id=123, 
            document_id=456, 
            filename="report.pdf")

# Error logging with exception context
logger.log_error(exception, {
    "operation": "upload_document",
    "user_id": 123
})

# Specific event types
logger.log_auth_event("user_login", user_id=123)
logger.log_security_event("invalid_token", ip_address="192.168.1.1")
```

**Features:**
- JSON structured output (Fluentd-compatible)
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Contextual fields (service name, timestamp, trace_id)
- Error serialization with stack traces
- Environment-aware (dev vs prod)

**metrics.py** - Prometheus Metrics
```python
from common.metrics import (
    record_operation,
    record_http_request,
    get_metrics
)

# Record operation duration
record_operation("document_upload", duration_seconds=1.23)

# Record HTTP request
record_http_request(method="POST", endpoint="/documents", status=200, duration=0.45)

# Expose metrics endpoint
@app.get("/metrics")
def metrics():
    return get_metrics()
```

**Metrics Provided:**
- `http_requests_total` - Counter of HTTP requests
- `http_request_duration_seconds` - Histogram of request durations
- `operation_duration_seconds` - Histogram of operation durations
- `database_connections` - Gauge of active DB connections
- Custom business metrics (documents_processed, pii_detected, etc.)

### 3. JavaScript Common Utilities (`javascript/common/`)

**logger.js** - Structured Logging (Node.js)
```javascript
const { logger, requestLogger } = require('./common/logger');

// Structured logging
logger.info('User registered', { userId: 123, email: 'user@example.com' });

// Express middleware
app.use(requestLogger);

// Error logging
logger.logError(error, { operation: 'register', email: 'user@example.com' });
```

**Features:**
- Winston-based logging
- JSON structured output
- Request logging middleware for Express
- Colorized console output in development
- File output in production

**metrics.js** - Prometheus Metrics (Node.js)
```javascript
const { register, metricsMiddleware, recordAuthAttempt } = require('./common/metrics');

// Express middleware
app.use(metricsMiddleware);

// Custom metrics
recordAuthAttempt('success', 'login');

// Expose metrics
app.get('/metrics', async (req, res) => {
  res.set('Content-Type', register.contentType);
  res.end(await register.metrics());
});
```

**Metrics Provided:**
- HTTP request metrics (same as Python)
- Authentication metrics
- Custom counters and histograms

## Distribution Strategy

**Option 1: Git Submodule (Current)**
```bash
# In each service repo
git submodule add https://github.com/enclavemd/shared enclavemd-shared
git submodule update --init --recursive

# Use in code
from enclavemd-shared.python.common.logger import logger
```

**Option 2: NPM Package (JavaScript)**
```bash
# Publish to npm
cd javascript
npm publish @enclavemd/common

# Install in services
npm install @enclavemd/common

# Use in code
const { logger } = require('@enclavemd/common');
```

**Option 3: PyPI Package (Python)**
```bash
# Publish to PyPI
cd python
python setup.py sdist
twine upload dist/*

# Install in services
pip install enclavemd-common

# Use in code
from enclavemd_common import logger
```

**Option 4: Copy Files (Simple)**
- Manually copy files to service repos
- Simplest but requires manual updates

## Code Generation

**gRPC Code Generation:**
```bash
# Python
python -m grpc_tools.protoc \
  -I. \
  --python_out=. \
  --grpc_python_out=. \
  proto/redaction.proto

# Node.js (if needed)
npx grpc_tools_node_protoc \
  --js_out=import_style=commonjs,binary:. \
  --grpc_out=grpc_js:. \
  proto/redaction.proto
```

## Benefits

1. **Consistency**: All services log and export metrics identically
2. **Maintainability**: Fix bugs once, benefit everywhere
3. **Observability**: Unified monitoring across all services
4. **Type Safety**: gRPC ensures correct service communication
5. **Onboarding**: New developers learn patterns once
6. **Testing**: Shared utilities are tested once, thoroughly

## Version Management

- Use semantic versioning (SemVer)
- Tag releases: `v1.0.0`, `v1.1.0`, etc.
- Services pin to specific versions
- Breaking changes require major version bump
- Changelog documents all changes
