import fs from 'fs';
import Stream from 'stream';
import { dirExists, mkdirp } from '../../utils';
import { WinstonModuleLog } from '../../config/winston';
import { TEError } from '../../error';

// Define module logger
const logger = WinstonModuleLog('data.ndjson.stream');

// Define module custom error
export class NdjsonError extends TEError {
  constructor(message: string) {
    super(message);
    Object.setPrototypeOf(this, NdjsonError.prototype);
  }
}

// Define module tracked open streams
const managedStreams: { [tag: string]: { [name: string]: ManagedNdjsonStream } } = {};

/**
 * Remove managed stream from module without closing
 * @param {string} filepath
 */
export const removeManagedStream = (filepath: string, tag: string): void => {
  if (filepath && tag && managedStreams[tag] && managedStreams[tag][filepath]) {
    const managedStream = managedStreams[tag][filepath];
    if (managedStream.interval) clearInterval(managedStream.interval);
    delete managedStreams[tag][filepath];
    logger.info(`Deleted managed stream for ${tag} ${filepath}`);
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
 * Close all managed ndjson streams for tag
 */
export const closeTaggedStreams = (tag: string): Promise<void> => {
  if (!tag || (tag && !managedStreams[tag])) {
    logger.warning(`No managed streams to close for ${tag || '<NO TAG>'}`);
    return Promise.resolve();
  }
  const allFilepaths = Object.keys(managedStreams[tag]);
  return Promise.allSettled(allFilepaths.map((filepath) => closeManagedStream(filepath, tag))).then((results) => {
    const successCount = results.filter((res) => res.status === 'fulfilled').length;
    const rejectedCount = results.filter((res) => res.status === 'rejected').length;
    if (rejectedCount)
      logger.warning(`Failed to close ${rejectedCount} streams for ${tag}; closed ${successCount} successfully`);
    else logger.info(`Closed ${successCount} streams for ${tag}`);
  });
};

/**
 * Close all active ndjson streams
 */
export const closeAllStreams = (): Promise<void> => {
  const allTags = Object.keys(managedStreams);
  return Promise.all(allTags.map(closeTaggedStreams)).then(() => undefined);
};

/**
 * Create a file write stream to specified ndjson file
 * @param {string} filename - name of file to open
 * @param {string} tag      - tag of managed stream
 * @returns {fs.WriteStream}
 */
export const fileWriteStream = (filepath: string, tag: string): fs.WriteStream => {
  const fileStream = fs.createWriteStream(filepath, { flags: 'a' });

  fileStream.on('open', () => {
    logger.debug(`Opened ${filepath.split('.').pop()} stream`);
  });
  fileStream.on('error', (err) => {
    logger.error('An error occurred with ndjson write stream', { error: err });
    closeManagedStream(filepath, tag);
  });
  fileStream.on('close', () => {
    logger.debug(`File ${filepath.split('.').pop()} closed`);
  });
  return fileStream;
};
/**
 * Create an ndjson managed stream to write into file
 * @param {string} filepath - filename to open as ndjson
 * @param {string} tag      - tag of managed stream
 * @returns {ManagedNdjsonStream}
 */
export const ndjsonManagedStream = async (filepath: string, tag: string): Promise<ManagedNdjsonStream> => {
  if (!filepath || !tag) throw new NdjsonError('No filepath or tag specified!');
  // Verify path exists, if not create necessary folders
  const pathParts = filepath.split('/');
  const pathDir = pathParts.slice(0, pathParts.length - 1).join('/');
  const pathDirExists = pathDir ? await dirExists(pathDir) : true;
  if (!pathDirExists) await mkdirp(pathDir);

  // Create a write stream
  const fileStream = fileWriteStream(filepath, tag);

  // Set interval to check for pulse
  const interval = setInterval(() => {
    // Clear interval if no stream found in store but found locally
    if (!(managedStreams[tag] && managedStreams[tag][filepath]) && interval) return clearInterval(interval);

    // If no heartbeats, remove stream
    if (managedStreams[tag] && managedStreams[tag][filepath].heartbeat === 0) return closeManagedStream(filepath, tag);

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
      fileStream.write(`${jsonChunk}\n`, async (err) => {
        if (err) {
          logger.error(`Encountered error writing to file stream; closing ${filepath}`, { error: err });
          await closeManagedStream(filepath, tag);
        }
      });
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
        removeManagedStream(filepath, tag);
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
export const getStream = async (filepath: string, tag: string): Promise<ManagedNdjsonStream> => {
  // Return managed stream if already created for file
  if (managedStreams[tag] && managedStreams[tag][filepath]) return managedStreams[tag][filepath];

  // Define managed write stream
  const ndjsonStream = await ndjsonManagedStream(filepath, tag);
  if (!managedStreams[tag]) managedStreams[tag] = { [filepath]: ndjsonStream };
  else managedStreams[tag][filepath] = ndjsonStream;
  return ndjsonStream;
};

export interface ManagedNdjsonStream {
  stream: Stream.Writable;
  heartbeat: number;
  interval: NodeJS.Timeout;
  close: () => Promise<void>;
}
