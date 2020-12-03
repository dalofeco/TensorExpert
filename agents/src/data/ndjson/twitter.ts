import path from 'path';
import { WinstonModuleLog } from '../../config/winston';
import { closeAllStreams, getStream } from './stream';
import { NdjsonHelper } from './helper';
import { Tweet } from '../../twitter';
import { mkdirp } from '../../utils';
import { path_config } from '../../config/env';

// Define module logger
const logger = WinstonModuleLog('data.ndjson.twitter');

/**
 * Create a twitter helper providing option to add tweet to ndjson via stream
 */
export const twitterNdjson = (name: string): Promise<TwitterNdjsonHelper> => {
  const sessionNow = new Date();
  const year = sessionNow.getFullYear();
  const month = (sessionNow.getMonth() + 1).toString().padStart(2, '0');
  const day = sessionNow.getDate().toString().padStart(2, '0');
  const sessionName = `session-${year}${month}${day}`;
  const sessionPath = path.join(path_config.ndjson_data, sessionName);
  const filename = `twitter-${name}.ndjson`;
  const filepath = path.join(sessionPath, filename);

  return mkdirp(sessionPath).then(() => ({
    name: sessionName,
    addTweet: (tweet: Tweet) => {
      const managedStream = getStream(filepath);
      managedStream.stream.write(tweet, (err) => {
        if (err) logger.error(err);
      });
    },
    close: (): Promise<void> => {
      return closeAllStreams().then((results) => {
        logger.info(
          `Successfully closed ${results.filter((r) => r.status === 'fulfilled').length}/${
            results.length
          } twitter streams`,
        );
      });
    },
  }));
};

export interface TwitterNdjsonHelper extends NdjsonHelper {
  name: string;
  addTweet: (tweet: Tweet) => void;
}

export default twitterNdjson;
