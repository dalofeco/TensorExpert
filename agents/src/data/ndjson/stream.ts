import fs from 'fs';
import path from 'path';
import Stream from 'stream';
import { dirExists, mkdirp } from '../../utils';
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
  close: () => Promise<void>;
}

// Define module tracked open streams
const managedStreams: { [tag: string]: { [name: string]: ManagedNdjsonStream } } = {};

/**
 * Remove managed stream from module without closing
 * @param {string} filepath
 */
export const removeManagedStream = (filepath: string, tag: string): void => {
  if (filepath && tag && managedStreams[tag] && managedStreams[tag][filepath]) {
    if (managedStreams[tag][filepath].interval) clearInterval(managedStreams[tag][filepath].interval);
    delete managedStreams[tag][filepath];
  } else logger.debug(`Stream ${tag} ${filepath} not found to remove`);
};

/**
 * Close and remove managed stream from module tracked
 * @param {string} filepath
 */
export const closeManagedStream = (filepath: string, tag: string): Promise<void> => {
  if (!filepath || !tag || !managedStreams[tag] || !managedStreams[tag][filepath]) {
    logger.debug(`Stream ${tag} ${filepath} not found to close`);
    return Promise.resolve();
  }

  return managedStreams[tag][filepath].close().then(() => {
    removeManagedStream(tag, filepath);
    logger.debug(`Closed ${tag} ${filepath} stream`);
  });
};

/**
 * Close all active ndjson streams
 */
export const closeAllStreams = (): Promise<void> => {

  const allTags = Object.keys(managedStreams);
  return Promise.allSettled(allTags.map(tag => {
    return Promise.all(allTags.map(tag => {
      const allFilepaths = Object.keys(managedStreams[tag]);
      return Promise.allSettled(allFilepaths.map(filepath => {
        return closeManagedStream(filepath, tag);
      }))
    }))
  })).then(() => {
    return undefined;
  })

    Object.keys(managedStreams).map((tag) =>
      Object.keys(managedStreams[tag]).map((stream) => closeManagedStream(stream, tag)),
    ),
  );
};

/**
 * Create a file write stream to specified ndjson file
 * @param {string} filename - name of file to open
 * @returns {fs.WriteStream}
 */
export const fileWriteStream = (filepath: string): fs.WriteStream => {
  const stream = fs.createWriteStream(filepath, { flags: 'a' });

  stream.on('open', () => {
    logger.debug(`Opened ${filepath.split('.').pop()} stream`);
  });
  stream.on('error', (err) => {
    logger.error('An error occurred with ndjson write stream', { error: err });
  });
  stream.on('close', () => {
    logger.debug(`File ${filepath.split('.').pop()} closed`);
  });
  return stream;
};
/**
 * Create an ndjson managed stream to write into file
 * @param {string} filepath  filename to open as ndjson
 * @returns {ManagedNdjsonStream}
 */
export const ndjsonManagedStream = async (filepath: string, tag: string): Promise<ManagedNdjsonStream> => {
  // Verify path exists, if not create necessary folders
  const pathParts = filepath.split(path.delimiter);
  const pathDir = pathParts.slice(0, pathParts.length - 1).join(path.delimiter);
  if (!(await dirExists(pathDir))) await mkdirp(pathDir);

  // Create a write stream
  const fileStream = fileWriteStream(filepath);

  // Set interval to check for pulse
  const interval = setInterval(() => {
    // Clear interval if no stream found in store but found locally
    if (!managedStreams[filepath] && interval) return clearInterval(interval);

    // If no heartbeats, remove stream
    if (managedStreams[filepath].heartbeat === 0) return closeManagedStream(filepath);

    return undefined;
  }, 15000);

  // Define writeable stream for managed stream
  const stream = new Stream.Writable({ objectMode: true });

  // Define managed stream
  const managedStream: ManagedNdjsonStream = {
    stream,
    heartbeat: 0,
    interval,
    close: () =>
      new Promise((resolve, reject) => {
        try {
          stream.end(() => resolve());
        } catch (e) {
          reject(e);
        }
      }),
  };

  // Implement stream writing handler
  stream._write = (chunk: object, _encoding: BufferEncoding, callback: (err?: Error) => void): void => {
    try {
      const jsonChunk = JSON.stringify(chunk);
      fileStream.write(`${jsonChunk}\n`);
      managedStream.heartbeat += 1;
      callback();
    } catch (err) {
      callback(err);
    }
  };

  // On stream end, close file and remove references
  stream._final = (callback: (err?: Error) => void) => {
    try {
      fileStream.on('close', () => {
        logger.info(`Closed file stream for ${filepath}`);
        removeManagedStream(filepath);
        callback();
      });
      fileStream.close();
    } catch (err) {
      callback(err);
    }
  };

  return managedStream;
};

/**
 * Get a managed stream that stringifies JSON and writes
 * @param {string} filepath - name of file to open
 */
export const getStream = (filepath: string): ManagedNdjsonStream => {
  // Return managed stream if already created for file
  if (managedStreams[filepath]) return managedStreams[filepath];

  // Define managed write stream
  const stream = ndjsonManagedStream(filepath);
  managedStreams[filepath] = stream;
  return stream;
};
