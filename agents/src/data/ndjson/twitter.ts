import path from 'path';
import { WinstonModuleLog } from '../../config/winston';
import { closeTaggedStreams, getStream } from './stream';
import { NdjsonHelper } from './helper';
import { Tweet } from '../../twitter';
import { path_config } from '../../config/env';

// Define module logger
const logger = WinstonModuleLog('data.ndjson.twitter');

/**
 * Create a twitter helper providing option to add tweet to ndjson via stream
 */
const twitterNdjson = async (name: string): Promise<TwitterNdjsonHelper> => {
  /**
   * Get current session name based datestring
   * @param {string} datestring     js parseable datestring
   * @returns {string}              session name
   */
  const getCurrentSessionName = (datestring: string): string => {
    const sessionNow = new Date(datestring);
    const year = sessionNow.getFullYear();
    const month = (sessionNow.getMonth() + 1).toString().padStart(2, '0');
    const day = sessionNow.getDate().toString().padStart(2, '0');
    return `session-${year}${month}${day}`;
  };

  // Define filename
  const filename = `twitter-${name}.ndjson`;

  /**
   * Get current file path from datestring
   * @param {string} datestring     js parseable datestring
   * @returns {string}              file path
   */
  const getCurrentFilepath = (datestring: string): string => {
    const sessionName = getCurrentSessionName(datestring);
    const sessionPath = path.join(path_config.ndjson_data, sessionName);
    return path.join(sessionPath, filename);
  };

  // Define functions to export
  const addTweet = async (tweet: Tweet) => {
    const filepath = getCurrentFilepath(tweet.created_at);
    const managedStream = await getStream(filepath, name);
    managedStream.stream.write(tweet, (err) => {
      if (err) logger.error(err);
    });
  };

  const close = async (): Promise<void> => {
    return closeTaggedStreams(name).then(() => {
      logger.info(`Successfully closed ${name} twitter streams`);
    });
  };

  return {
    addTweet,
    close,
  };
};

export interface TwitterNdjsonHelper extends NdjsonHelper {
  addTweet: (tweet: Tweet) => Promise<void>;
}

export default twitterNdjson;
