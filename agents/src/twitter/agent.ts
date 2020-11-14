import { Agent, AgentGenerator } from '../agent';
import { WinstonModuleLog } from '../config/winston';
import { Tweet } from '.';
import monitorTwitter from './monitor';
import twitterNdjson from '../data/ndjson/twitter';

// Define module logger
const logger = WinstonModuleLog('twitter.agent');

export const twitterAgent: AgentGenerator<TwitterAgentHandlers> = async (
  handlers: TwitterAgentHandlers,
  filters: TweetFilter[] = [],
): Promise<TwitterAgent> => {
  let processedTweets = 0;
  let intervalProcessedTweets = 0;

  const interval = 60000;
  const progressInterval = setInterval(() => {
    logger.info(
      `Processed ${intervalProcessedTweets}/${processedTweets} tweets in the last ${interval / 1000} seconds`,
    );
    intervalProcessedTweets = 0;
  }, interval);

  const onTweet = (tweet: Tweet): void => {
    if (filters.every((filter) => filter(tweet))) {
      processedTweets += 1;
      intervalProcessedTweets += 1;
      handlers.onTweet(tweet);
    }
  };

  const disconnectTwitter = await monitorTwitter({
    onTweet,
    onOpen: handlers.onOpen,
    onClose: handlers.onClose,
  });

  const disconnect = (): Promise<void> => {
    if (progressInterval) clearInterval(progressInterval);
    return disconnectTwitter().then(() => (handlers.onClose ? handlers.onClose() : undefined));
  };

  const agent: TwitterAgent = {
    disconnect,
  };
  return agent;
};

export default () => {
  const twitterNdjsonHelper = twitterNdjson();
  const userFilter: TweetFilter = (tweet: Tweet) => {
    return tweet.user_followers > 100 && tweet.user_following > 100;
  };
  const handlers: TwitterAgentHandlers = {
    onTweet: twitterNdjsonHelper.addTweet,
  };
  return twitterAgent(handlers, [userFilter]);
};

export type TwitterAgent = Agent;
export interface TwitterAgentHandlers {
  onOpen?: () => void;
  onTweet: (tweet: Tweet) => void;
  onClose?: () => void;
}
export type TweetFilter = (tweet: Tweet) => boolean;
