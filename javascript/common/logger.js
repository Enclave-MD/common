const winston = require('winston');

// Create logger instance
const logger = winston.createLogger({
  level: process.env.LOG_LEVEL || 'info',
  format: winston.format.combine(
    winston.format.timestamp(),
    winston.format.errors({ stack: true }),
    winston.format.json()
  ),
  defaultMeta: {
    service: 'auth-service',
    version: process.env.npm_package_version || '1.0.0'
  },
  transports: [
    new winston.transports.Console({
      format: winston.format.json()
    })
  ]
});

// Add request logging middleware
const requestLogger = (req, res, next) => {
  const start = Date.now();
  
  // Log request
  logger.info('Request received', {
    method: req.method,
    url: req.url,
    userAgent: req.get('User-Agent'),
    ip: req.ip || req.connection.remoteAddress,
    requestId: req.headers['x-request-id'] || 'unknown'
  });

  // Override res.end to log response
  const originalEnd = res.end;
  res.end = function(chunk, encoding) {
    const duration = Date.now() - start;
    
    logger.info('Response sent', {
      method: req.method,
      url: req.url,
      statusCode: res.statusCode,
      duration: `${duration}ms`,
      requestId: req.headers['x-request-id'] || 'unknown'
    });
    
    originalEnd.call(this, chunk, encoding);
  };
  
  next();
};

// Error logging helper
const logError = (error, context = {}) => {
  logger.error('Error occurred', {
    message: error.message,
    stack: error.stack,
    ...context
  });
};

// Security event logging
const logSecurityEvent = (event, details = {}) => {
  logger.warn('Security event', {
    event,
    ...details,
    level: 'security'
  });
};

// Authentication event logging
const logAuthEvent = (event, userId = null, details = {}) => {
  logger.info('Authentication event', {
    event,
    userId,
    ...details,
    level: 'auth'
  });
};

module.exports = {
  logger,
  requestLogger,
  logError,
  logSecurityEvent,
  logAuthEvent
};