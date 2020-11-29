import { WinstonModuleLog } from '../../config/winston';
import { Tweet } from '../../twitter';
import { NdjsonHelper } from './helper';
import { closeAllStreams, getStream } from './stream';

const logger = WinstonModuleLog('data.ndjson.twitter');

/**
 * Create a twitter helper providing option to add tweet to json via stream
 */
export const twitterNdjson = (prefix: string): TwitterNdjsonHelper => {
  return {
    addTweet: (tweet: Tweet) => {
      const now = new Date(tweet.created_at);
      const datestring = `${now.getFullYear()}${now.getMonth()}${now.getDate()}`;
      const filename = `twitter-${prefix}-${datestring}.ndjson.gz`;
      const managedStream = getStream(filename);
      managedStream.stream.write(tweet, (err) => {
        if (err) logger.error(err);
      });
    },
    close: closeAllStreams,
  };
};

export interface TwitterNdjsonHelper extends NdjsonHelper {
  addTweet: (tweet: Tweet) => void;
}

export default twitterNdjson;
