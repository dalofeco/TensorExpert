import Stream from 'stream';
import { TwitterApiConfig } from '../config/api';
import TwitterAxios from './axios';
import { WinstonModuleLog } from '../config/winston';
import { Tweet, TwitterApiError, TwitterRateLimitingError } from '.';
import { Agent, AgentError } from '../agent';
import { parseRawTweet, tweetFields } from './tweet';

// Define module logger

export type OnTweetHandler = (tweet: Tweet) => Promise<void>;
export type TwitterMonitorAgent = Agent;

interface MonitorTwitterHandlers {
  onOpen?: () => void;
  onClose?: () => void;
  onTweet: (tweet: Tweet) => void;
  onError?: (err: Error) => void;
}

/**
 * Construct a monitor filtered agent
 * @param {MonitorTwitterHandlers} handlers
 * @returns promise resolving to async disconnect function
 */
const monitorAgent = (
  name: string,
  handlers: MonitorTwitterHandlers,
  endpoint: string,
  twitterToken: string,
): Promise<() => Promise<void>> => {
  const logger = WinstonModuleLog('twitter.monitor');

  /**
   * Handle stream errors
   * @param {Error} err
   */
  const onError = (err: Error) => {
    logger.debug(`Got error from ${name} Twitter API`, { error: err });
  };

  /**
   * Handle stream data chunk
   * @param {any} chunk
   */
  const onData = (chunk: any): void => {
    // Handle undefined data
    if (!chunk) {
      logger.warning(`Got no data in ${name} data handler function!`);
      return;
    }

    const rawData = chunk.toString();

    let jsonData: any;
    try {
      jsonData = JSON.parse(rawData);
    } catch (err) {
      logger.warning('Failed to parse JSON data');
    }

    // Only if data was parsed
    if (jsonData) {
      // Check errors supplied via stream
      if (jsonData.errors) {
        logger.error(`Got ${jsonData.errors.length} errors from ${name} twitter stream`);
        jsonData.errors.map((err: object) => logger.error(JSON.stringify(err, null, 2)));
        return;
      }

      // Parse tweet and invoke handler
      const tweet = parseRawTweet(jsonData);
      if (tweet) handlers.onTweet(tweet);
    }
  };

  /**
   * Handle twitter stream close event
   * @param {Error | null | undefined} err
   */
  const onClose = (err?: Error | null) => {
    if (err) logger.error(`Closed ${name} twitter monitoring connection with error`, { error: err });
    logger.info(`Disconnected from ${name} Twitter API`);
    if (handlers.onClose) handlers.onClose();
  };

  // Verify filter rules and request monitor subscription
  return TwitterAxios(twitterToken)
    .get(endpoint, {
      params: { ...tweetFields },
      responseType: 'stream',
      timeout: 31000,
    })
    .then((res) => {
      if (res.status !== 200) throw new TwitterApiError(`Invalid response code when initiating ${name} stream!`);

      logger.info(`Initiated connection with ${name} Twitter API (${res.status})`);
      const stream = res.data as Stream.Readable;
      let heartbeatsSinceData = 0;
      const heartbeatsTimeout = 60; // 20 mins

      const onRawData = (raw: any) => {
        const rawData = raw.toString();
        // Handle heartbeat
        if (rawData.length === 2 && rawData[0] === '\r' && rawData[1] === '\n') {
          heartbeatsSinceData += 1;
          logger.debug(`Got ${name} heartbeat ${heartbeatsSinceData}`);
          if (heartbeatsSinceData > heartbeatsTimeout) {
            logger.warning(`Disconnecting ${name} after ${heartbeatsTimeout} heartbeats with no data`);
            stream.destroy();
          }
        } else {
          heartbeatsSinceData = 0;
          onData(raw);
        }
      };

      // Define stream handlers
      stream.on('data', onRawData);
      stream.on('error', onError);
      stream.on('close', onClose);

      // Call on open handler
      if (handlers.onOpen) handlers.onOpen();

      const stop = () =>
        new Promise<void>((resolve) => {
          stream.on('error', (err?: Error) => logger.warning(`Stream ${name} error on closing`, { error: err }));
          stream.on('close', (err?: Error) => {
            onClose(err);
            resolve();
          });
          stream.destroy(new Error(`Client closed ${name} connection`));
        });

      return stop;
    })
    .catch((err) => {
      if (err.response) {
        if (err.response.status === 400) {
          logger.warning(`Not authenticated to ${name} API!`);
          throw new TwitterApiError(`Not authenticated to ${name} API!`);
        }
        if (err.response.status === 429) {
          logger.warning(`Twitter API ${name} is imposing rate limiting.`);
          throw new TwitterRateLimitingError(`Twitter API ${name} is imposing rate limiting.`);
        }
      }
      logger.error(`An unknown error occurred with the ${name} twitter stream.`, { error: err });
      throw new AgentError(`An unknown error occurred with the ${name} twitter stream.`);
    });
};

export const monitorFilteredAgent = (handlers: MonitorTwitterHandlers) =>
  monitorAgent(
    'filter',
    handlers,
    TwitterApiConfig.endpoints.filter.stream,
    TwitterApiConfig.endpoints.filter.bearerToken,
  );

export const monitorSampledAgent = (handlers: MonitorTwitterHandlers) =>
  monitorAgent(
    'sample',
    handlers,
    TwitterApiConfig.endpoints.sample.stream,
    TwitterApiConfig.endpoints.sample.bearerToken,
  );
