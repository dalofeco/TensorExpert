import Stream from 'stream';
import path from 'path';
import fs from 'fs';

import { path_config } from '../config/env';
import { WinstonModuleLog } from '../config/winston';
import { PriceTickEntry } from '../crypto';
import { Tweet } from '../twitter';
import { OrderBook } from '../schema';
import { CoinbaseBookMessage } from '../crypto/coinbase/book';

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
    logger.info(`Opened ${filename} stream`);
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
const closeStream = (name: string): void => {
  if (name && managedStreams[name]) {
    if (managedStreams[name].interval) clearInterval(managedStreams[name].interval);
    managedStreams[name].stream?.end();
    delete managedStreams[name];
    logger.debug(`Closed ${name} stream`);
  } else logger.debug(`Stream ${name} not found to delete`);
};

/**
 * Close all active ndjson streams
 */
export const closeAllStreams = (): void => {
  Object.keys(managedStreams).forEach(closeStream);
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
    if (managedStreams[filename].heartbeat === 0) return closeStream(filename);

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
      closeStream(filename);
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
    addTickerEntry: (tick: PriceTickEntry, currencyPair: string) => {
      const now = new Date(tick.time);
      const datestring = `${now.getFullYear()}${now.getMonth()}${now.getDate()}`;
      const filename = `${exchange}-${currencyPair}-${datestring}.ndjson`;
      const managedStream = getStream(filename);
      managedStream.stream.write(tick, (err) => {
        if (err) logger.error(err);
      });
    },
    addOrderBookSnapshot: (orderBook: OrderBook, currencyPair: string) => {
      const now = new Date();
      const datestring = `${now.getFullYear()}${now.getMonth()}${now.getDate()}-${now.getHours()}`;
      const filename = `${exchange}-${currencyPair}-book-${datestring}.ndjson`;
      const managedStream = getStream(filename);
      managedStream.stream.write(orderBook, (err) => {
        if (err) logger.error(err);
        else closeStream(filename);
      });
    },
    addOrderMessage: (orderMsg: CoinbaseBookMessage, currencyPair: string) => {
      const now = new Date(orderMsg.time);
      const datestring = `${now.getFullYear()}${now.getMonth()}${now.getDate()}`;
      const filename = `${exchange}-${currencyPair}-book-orders-${datestring}.ndjson`;
      const managedStream = getStream(filename);
      managedStream.stream.write(orderMsg, (err) => {
        if (err) logger.error(err);
      });
    },
    close: closeAllStreams,
  };
};

/**
 * Create a twitter helper providing option to add tweet to json via stream
 */
export const twitterNdjson = (): TwitterNdjsonHelper => {
  return {
    addTweet: (tweet: Tweet) => {
      const now = new Date(tweet.created_at);
      const datestring = `${now.getFullYear()}${now.getMonth()}${now.getDate()}`;
      const filename = `twitter-${datestring}.ndjson`;
      const managedStream = getStream(filename);
      managedStream.stream.write(tweet, (err) => {
        if (err) logger.error(err);
      });
    },
    close: closeAllStreams,
  };
};

interface NdjsonHelper {
  close: () => void;
}

interface CryptoNdjsonHelper extends NdjsonHelper {
  addTickerEntry: (priceTick: PriceTickEntry, currencyPair: string) => void;
  addOrderMessage: (orderMsg: CoinbaseBookMessage, currencyPair: string) => void;
  addOrderBookSnapshot: (orderBook: OrderBook, currencyPair: string) => void;
}

interface TwitterNdjsonHelper extends NdjsonHelper {
  addTweet: (tweet: Tweet) => void;
}

interface ManagedNdjsonStream {
  stream: Stream.Writable;
  heartbeat: number;
  interval: NodeJS.Timeout;
}
