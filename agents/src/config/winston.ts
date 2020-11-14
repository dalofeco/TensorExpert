import path from 'path';
import winston from 'winston';
import { v4 as uuid4 } from 'uuid';
import * as config from './env';
import { path_config } from './env';
import 'winston-daily-rotate-file';

// Give all log messages a uuid with this formatter
const uuidFormatter = winston.format((info: any) => {
  const newInfo = { ...info };
  newInfo.id = uuid4();
  return newInfo;
})();

// Define log levels
let logLevel = 'info';
if (config.development) logLevel = 'debug';
else if (config.testing) logLevel = 'warning';

// Define logger options for console
const options = {
  console: {
    level: logLevel,
    handleExceptions: false,
    format: winston.format.combine(
      winston.format.timestamp({ format: 'YYYY-MM-DD HH:mm:ss' }),
      winston.format.printf(
        ({ timestamp, message, service, module, level, error, noStack }) =>
          `[${service} ${module} ${level.toUpperCase()}] ${timestamp} - ${message}${
            error && noStack ? `: [${error.name}]: ${error.message}` : ''
          }${error && !noStack && error.stack ? `\n${error.stack}` : ''}`,
      ),
    ),
  },
};

// Define winston logger transports
const transports: winston.transport[] = [];

// Always console logging
transports.push(new winston.transports.Console(options.console));

// PRODUCTION
if (config.production) {
  // Info file log with monthly rotation
  transports.push(
    new winston.transports.DailyRotateFile({
      filename: path.join(path_config.logs, 'tensorexpert-info-%DATE%.log'),
      format: winston.format.combine(uuidFormatter, winston.format.timestamp(), winston.format.json()),
      datePattern: 'YYYY-MM-DD',
      zippedArchive: true,
      maxSize: '20m',
      maxFiles: '30d',
      level: 'info',
    }),
  );

  // Error file log with monthly rotation
  transports.push(
    new winston.transports.DailyRotateFile({
      filename: path.join(path_config.logs, 'tensorexpert-error-%DATE%.log'),
      format: winston.format.combine(uuidFormatter, winston.format.timestamp(), winston.format.json()),
      datePattern: 'YYYY-MM-DD',
      zippedArchive: true,
      maxSize: '20m',
      maxFiles: '30d',
      level: 'error',
    }),
  );

  // Debug file log with daily rotation
  transports.push(
    new winston.transports.DailyRotateFile({
      filename: path.join(path_config.logs, 'tensorexpert-debug-%DATE%.log'),
      format: winston.format.combine(uuidFormatter, winston.format.timestamp(), winston.format.json()),
      datePattern: 'YYYY-MM-DD',
      zippedArchive: true,
      maxSize: '20m',
      maxFiles: '1d',
      level: 'debug',
    }),
  );
}

// DEVELOPMENT
if (config.development && !config.testing) {
  // Error file log with rotation
  transports.push(
    new winston.transports.DailyRotateFile({
      filename: path.join(path_config.logs, 'tensorexpert-dev-error-%DATE%.log'),
      format: winston.format.combine(uuidFormatter, winston.format.timestamp(), winston.format.json()),
      datePattern: 'YYYY-MM-DD',
      zippedArchive: true,
      maxSize: '20m',
      maxFiles: '30d',
      level: 'error',
    }),
  );

  // Info file log with rotation
  transports.push(
    new winston.transports.DailyRotateFile({
      filename: path.join(path_config.logs, 'tensorexpert-dev-info-%DATE%.log'),
      format: winston.format.combine(uuidFormatter, winston.format.timestamp(), winston.format.json()),
      datePattern: 'YYYY-MM-DD',
      zippedArchive: true,
      maxSize: '20m',
      maxFiles: '30d',
      level: 'info',
    }),
  );
}

// Create the logger with defined transports
const logger = winston.createLogger({
  defaultMeta: { service: 'agents', module: 'global' },
  levels: winston.config.syslog.levels,
  transports,
});

// Create a stream for express middleware logging
export const WinstonStream = (module: string) => ({
  write: (message: string): void => {
    logger.debug(message, { module });
  },
});

interface WinstonModuleLogMeta {
  module?: string;
  level?: string;
  error?: Error;
  noStack?: boolean;
  [key: string]: any;
}

const logFunctionFactory = (level: string, defaultMeta: WinstonModuleLogMeta) => (
  message: Error | string,
  meta?: WinstonModuleLogMeta,
): void => {
  logger.log(level, message instanceof Error ? message.toString() : message, {
    ...defaultMeta,
    error: message instanceof Error ? message : undefined,
    ...meta,
  });
};

export const WinstonModuleLog = (module: string) => ({
  emerg: logFunctionFactory('emerg', { module }),
  alert: logFunctionFactory('alert', { module }),
  crit: logFunctionFactory('crit', { module }),
  error: logFunctionFactory('error', { module }),
  warning: logFunctionFactory('warning', { module }),
  notice: logFunctionFactory('notice', { module }),
  info: logFunctionFactory('info', { module }),
  debug: logFunctionFactory('debug', { module }),
});

export default logger;
