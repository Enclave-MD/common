# EnclaveMD Shared

Shared code, proto definitions, and common utilities for EnclaveMD services.

## 📁 Structure

- `proto/` - gRPC protocol buffer definitions
- `python/common/` - Shared Python utilities (logger, metrics)
- `javascript/common/` - Shared JavaScript utilities (logger, metrics)

## 🔧 Usage

### Proto Files

Proto files can be used via:
1. Git submodule (recommended)
2. Copying proto files to service repos
3. Publishing as npm/pypi packages

### Python Common Utilities

```python
from common.logger import logger
from common.metrics import record_operation
```

### JavaScript Common Utilities

```javascript
const { logger } = require('./common/logger');
const { metrics } = require('./common/metrics');
```

## 📦 Distribution

This repository can be:
- Used as a Git submodule in service repositories
- Published to npm/pypi as packages
- Copied into service repositories

## 🤝 Contributing

See contributing guidelines in the main EnclaveMD repository.

## 📄 License

MIT License
