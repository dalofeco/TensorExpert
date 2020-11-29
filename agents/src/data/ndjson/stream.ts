import fs from 'fs';
import path from 'path';
import zlib from 'zlib';
import Stream from 'stream';
import { path_config } from '../../config/env';
import { WinstonModuleLog } from '../../config/winston';
import { TEError } from '../../error';

// Define module logger
const logger = WinstonModuleLog('data.ndjson.stream');

export class NdjsonError extends TEError {
  constructor(message: string) {
    super(message);
    Object.setPrototypeOf(this, NdjsonError.prototype);
  }
}

export interface ManagedNdjsonStream {
  stream: Stream.Writable;
  heartbeat: number;
  interval: NodeJS.Timeout;
  close: () => void;
}

// Define module tracked open streams
const managedStreams: { [name: string]: ManagedNdjsonStream } = {};

/**
 * Remove managed stream from module without closing
 * @param {string} name
 */
export const removeManagedStream = (name: string): void => {
  if (name && managedStreams[name]) {
    if (managedStreams[name].interval) clearInterval(managedStreams[name].interval);
    delete managedStreams[name];
  } else logger.debug(`Stream ${name} not found to remove`);
};

/**
 * Close and remove managed stream from module tracked
 * @param {string} name
 */
export const closeManagedStream = (name: string): void => {
  if (name && managedStreams[name]) {
    managedStreams[name].close();
    removeManagedStream(name);
    logger.debug(`Closed ${name} stream`);
  } else logger.debug(`Stream ${name} not found to close`);
};

/**
 * Close all active ndjson streams
 */
export const closeAllStreams = (): void => {
  Object.keys(managedStreams).forEach(closeManagedStream);
};

/**
 * Create a file write stream to specified ndjson file
 * @param {string} filename - name of file to open
 * @returns {fs.WriteStream}
 */
export const fileWriteStream = (filename: string): fs.WriteStream => {
  const filepath = path.join(path_config.ndjson_data, filename);
  const stream = fs.createWriteStream(filepath, { flags: 'a' });

  stream.on('open', () => {
    logger.debug(`Opened ${filename} stream`);
  });
  stream.on('error', (err) => {
    logger.error('An error occurred with ndjson write stream', { error: err });
  });
  stream.on('close', () => {
    logger.debug(`${filename} closed`);
  });
  return stream;
};
/**
 * Create an ndjson managed stream to write into file
 * @param {string} filename  filename to open as ndjson
 * @returns {ManagedNdjsonStream}
 */
export const ndjsonManagedStream = (filename: string): ManagedNdjsonStream => {
  const fileStream = fileWriteStream(filename);

  // Set interval to check for pulse
  const interval = setInterval(() => {
    // Clear interval if no stream found in store but found locally
    if (!managedStreams[filename] && interval) return clearInterval(interval);

    // If no heartbeats, remove stream
    if (managedStreams[filename].heartbeat === 0) return closeManagedStream(filename);

    return undefined;
  }, 15000);

  // Define writeable stream for managed stream
  const stream = new Stream.Writable({ objectMode: true });

  // Define managed stream
  const managedStream: ManagedNdjsonStream = {
    stream,
    heartbeat: 0,
    interval,
    close: () => stream.end(),
  };

  // Define Gzip
  const gzip = zlib.createGzip();
  gzip.on('data', (data) => fileStream.write(data));
  gzip.on('error', (err) => logger.error(err));
  gzip.on('close', () => logger.info(`Closed gzip stream for ${filename}`));

  // Implement stream writing handler
  stream._write = (chunk: object, _encoding: BufferEncoding, callback: (err?: Error) => void): void => {
    try {
      const jsonChunk = JSON.stringify(chunk);
      gzip.write(`${jsonChunk}\n`);
      managedStream.heartbeat += 1;
      callback();
    } catch (err) {
      callback(err);
    }
  };

  // On stream end, close file and remove references
  stream._final = (callback: (err?: Error) => void) => {
    try {
      gzip.close();
      fileStream.close();
      removeManagedStream(filename);
      callback();
    } catch (err) {
      callback(err);
    }
  };

  return managedStream;
};

/**
 * Get a managed stream that stringifies JSON and writes
 * @param {string} filename - name of file to open
 */
export const getStream = (filename: string): ManagedNdjsonStream => {
  // Return managed stream if already created for file
  if (managedStreams[filename]) return managedStreams[filename];

  // Define managed write stream
  const stream = ndjsonManagedStream(filename);
  managedStreams[filename] = stream;
  return stream;
};
