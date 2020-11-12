import Stream from 'stream';
import path from 'path';
import fs from 'fs';

import { path_config } from '../config/env';
import { WinstonModuleLog } from '../config/winston';
import { PriceTickEntry } from '../crypto';
import { Tweet } from '../twitter';

const logger = WinstonModuleLog('data.ndjson');

// Define module tracked open streams
const managedStreams: { [name: string]: ManagedNdjsonStream } = {};

/**
 * Create a file write stream to specified ndjson file
 * @param {string} filename - name of file to open
 * @returns {fs.WriteStream}
 */
const fileWriteStream = (filename: string): fs.WriteStream => {
  const filepath = path.join(path_config.ndjson_data, filename);
  const stream = fs.createWriteStream(filepath, { flags: 'a' });
  stream.on('open', () => {
    logger.info(`${filename} opened`);
  });
  stream.on('error', (err) => {
    logger.error('An error occurred with ndjson write stream', { error: err });
  });
  stream.on('close', () => {
    logger.info(`${filename} closed`);
  });
  return stream;
};

/**
 * Remove managed stream from module tracked
 * @param {string} name
 */
const removeManagedStream = (name: string): void => {
  if (name && managedStreams[name]) {
    if (managedStreams[name].interval) clearInterval(managedStreams[name].interval);
    delete managedStreams[name];
    logger.debug(`Closed ${name} stream`);
  } else logger.debug(`Stream ${name} not found to delete`);
};

/**
 * Get a managed stream that stringifies JSON and writes
 * @param {string} filename - name of file to open
 */
const getStream = (filename: string): ManagedNdjsonStream => {
  // Return managed stream if already created for file
  if (managedStreams[filename]) return managedStreams[filename];

  // Define file write stream
  const fileStream = fileWriteStream(filename);

  // Set interval to check for pulse
  const interval = setInterval(() => {
    // Clear interval if no stream found in store but found locally
    if (!managedStreams[filename] && interval) return clearInterval(interval);

    // If no heartbeats, remove stream
    if (managedStreams[filename].heartbeat === 0) return removeManagedStream(filename);

    return undefined;
  }, 15000);

  // Define writeable stream for managed stream
  const stream = new Stream.Writable({ objectMode: true });

  // Define managed stream
  const managedStream: ManagedNdjsonStream = {
    stream,
    heartbeat: 0,
    interval,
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
      fileStream.close();
      removeManagedStream(filename);
      callback();
    } catch (err) {
      callback(err);
    }
  };

  managedStreams[filename] = managedStream;
  return managedStream;
};

/**
 * Creates a crypto helper to providing option to add price tick to json via stream
 * @param {string} exchange
 * @param {string} currencyPair
 */
export const cryptoNdjson = (exchange: string): CryptoNdjsonHelper => {
  return {
    addEntry: (tick: PriceTickEntry, currencyPair: string) => {
      const now = new Date(tick.time);
      const datestring = `${now.getFullYear()}${now.getMonth()}${now.getDate()}`;
      const filename = `${exchange}-${currencyPair}-${datestring}.ndjson`;
      const managedStream = getStream(filename);
      managedStream.stream.write(tick, (err) => {
        if (err) logger.error(err);
      });
    },
  };
};

/**
 * Create a twitter helper providing option to add tweet to json via stream
 */
export const twitterNdjson = (): TwitterNdjsonHelper => {
  return {
    addEntry: (tweet: Tweet) => {
      const now = new Date(tweet.created_at);
      const datestring = `${now.getFullYear()}${now.getMonth()}${now.getDate()}`;
      const filename = `twitter-${datestring}.ndjson`;
      const managedStream = getStream(filename);
      managedStream.stream.write(tweet, (err) => {
        if (err) logger.error(err);
      });
    },
  };
};

interface NdjsonHelper {
  addEntry: any;
}

interface CryptoNdjsonHelper extends NdjsonHelper {
  addEntry: (priceTick: PriceTickEntry, currencyPair: string) => void;
}

interface TwitterNdjsonHelper extends NdjsonHelper {
  addEntry: (tweet: Tweet) => void;
}

interface ManagedNdjsonStream {
  stream: Stream.Writable;
  heartbeat: number;
  interval: NodeJS.Timeout;
}
