import fs from 'fs';
import zlib from 'zlib';
import { obj as PumpifyObject } from 'pumpify';
import ndjson from 'ndjson';
import Stream from 'stream';
import { dirExists, mkdirp } from '../../utils';
import { WinstonModuleLog } from '../../config/winston';
import { TEError } from '../../error';

// Define module logger
const logger = WinstonModuleLog('data.ndjson.stream_gz');

// Define module custom error
export class NdjsonError extends TEError {
  constructor(message: string) {
    super(message);
    Object.setPrototypeOf(this, NdjsonError.prototype);
  }
}

// Define module tracked open streams
const managedStreams: { [tag: string]: { [name: string]: NdjsonStream } } = {};

/**
 * Remove managed stream from module without closing
 * @param {string} filepath
 */
const removeManagedStream = (filepath: string, tag: string): void => {
  if (filepath && tag && managedStreams[tag] && managedStreams[tag][filepath]) {
    delete managedStreams[tag][filepath];
    logger.info(`Deleted managed stream for ${tag} ${filepath}`);
  } else logger.debug(`Stream ${tag} ${filepath} not found to remove`);
};

/**
 * Close and remove managed stream from module tracked
 * @param {string} filepath
 */
const closeManagedStream = (filepath: string, tag: string): Promise<void> => {
  if (!filepath || !tag || !managedStreams[tag] || !managedStreams[tag][filepath]) {
    logger.warning(`Stream ${tag} ${filepath} not found to close`);
    return Promise.resolve();
  }

  return managedStreams[tag][filepath].close().then(() => {
    removeManagedStream(tag, filepath);
    logger.info(`Closed ${tag} ${filepath} stream`);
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
 * Create an ndjson managed stream to write into file
 * @param {string} filepath - filename to open as ndjson
 * @param {string} tag      - tag of managed stream
 * @returns {NdjsonStream}
 */
export const ndjsonStream = async (filepath: string, tag: string): Promise<NdjsonStream> => {
  if (!filepath || !tag) throw new NdjsonError('No filepath or tag specified!');
  // Verify path exists, if not create necessary folders
  const pathParts = filepath.split('/');
  const pathDir = pathParts.slice(0, pathParts.length - 1).join('/');
  const pathDirExists = pathDir ? await dirExists(pathDir) : true;
  if (!pathDirExists) await mkdirp(pathDir);

  // Define filestream
  const filestream = fs.createWriteStream(filepath, { flags: 'a' });

  // Define writeable stream for managed stream
  const stream = new PumpifyObject(ndjson.stringify({ objectMode: true }), zlib.createGzip(), filestream);

  // Set interval to check for bytes written and close if inactive
  let bytesWritten: number = 0;
  let interval: NodeJS.Timeout | undefined;

  // Define interval function
  interval = setInterval(() => {
    // If no new data written to stream in interval
    if (bytesWritten === filestream.bytesWritten) {
      // Assert interval is defined to clear it
      if (interval) {
        clearInterval(interval);
        interval = undefined;
      }

      // End the writeable stream
      stream.end();
    }
    // Update bytes written by stream
    bytesWritten = filestream.bytesWritten;
  }, 15000);

  // Log errors on stream pipeline error
  stream.on('error', (err) => {
    logger.error(`An error ocurred with file strem ${tag} ${filepath}`, { error: err });
  });

  // Define end handler to clean up interval
  stream.on('end', () => {
    if (interval) clearInterval(interval);
  });

  // Define managed stream
  const managedStream: NdjsonStream = {
    stream,
    close: () =>
      new Promise((resolve, reject) => {
        try {
          stream.end(() => resolve());
        } catch (e) {
          reject(e);
        }
      }),
  };

  return managedStream;
};

/**
 * Get a managed stream that stringifies JSON and writes
 * @param {string} filepath - name of file to open
 */
export const getStream = async (filepath: string, tag: string): Promise<NdjsonStream> => {
  // Return managed stream if already created for file
  if (managedStreams[tag] && managedStreams[tag][filepath]) return managedStreams[tag][filepath];

  // Define managed write stream
  const stream = await ndjsonStream(filepath, tag);
  if (!managedStreams[tag]) managedStreams[tag] = { [filepath]: stream };
  else managedStreams[tag][filepath] = stream;
  return stream;
};

export interface NdjsonStream {
  stream: Stream.Writable;
  close: () => Promise<void>;
}
