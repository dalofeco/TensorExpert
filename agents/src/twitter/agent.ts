import { Agent, AgentGenerator } from '../agent';
import { WinstonModuleLog } from '../config/winston';
import { Tweet } from '.';
import { monitorFilteredAgent, monitorSampledAgent } from './monitor';
import twitterNdjson from '../data/ndjson/twitter';
import { verifyRules } from './rules';

// Define module logger
const logger = WinstonModuleLog('twitter.agent');

type TwitterAgentConstructor = (
  handlers: TwitterAgentHandlers,
  filters: TweetFilter[],
  monitor: typeof monitorFilteredAgent,
) => Promise<TwitterAgent>;

export const twitterAgent: TwitterAgentConstructor & AgentGenerator<TwitterAgentHandlers> = async (
  handlers: TwitterAgentHandlers,
  filters: TweetFilter[] = [],
  monitor: typeof monitorFilteredAgent,
  typeTag: string = 'generic',
): Promise<TwitterAgent> => {
  let totalProcessedTweets = 0;
  let intervalProcessedTweets = 0;

  // Define progress interval
  let progressInterval: NodeJS.Timeout | undefined;
  const interval = 60000;

  /**
   * Connection open handler registers interval and delegates to handler chain
   */
  const onOpen = (): void => {
    // Set progress interval
    progressInterval = setInterval(() => {
      logger.info(
        `Processed ${intervalProcessedTweets}/${totalProcessedTweets} ${typeTag} tweets in the last ${
          interval / 1000
        } seconds`,
      );
      intervalProcessedTweets = 0;
    }, interval);

    logger.info(`Twitter ${typeTag} agent connected`);
    // Call on open handler
    if (handlers.onOpen) handlers.onOpen();
  };

  /**
   * Tweet event handler filters and delegates to handler chain
   * @param {Tweet} tweet
   */
  const onTweet = (tweet: Tweet): void => {
    if (filters.every((filter) => filter(tweet))) {
      totalProcessedTweets += 1;
      intervalProcessedTweets += 1;
      handlers.onTweet(tweet);
    }
  };

  /**
   * Close event handler cleans up and delegates to handler chain
   */
  const onClose = (): void => {
    if (progressInterval) {
      clearInterval(progressInterval);
      progressInterval = undefined;
    }
    if (handlers.onClose) handlers.onClose();
  };

  const disconnectTwitter = await monitor({
    onTweet,
    onOpen,
    onClose,
  });

  const disconnect = (): Promise<void> => {
    return disconnectTwitter();
  };

  const agent: TwitterAgent = {
    disconnect,
  };
  return agent;
};

export type TwitterAgent = Agent;
export interface TwitterAgentHandlers {
  onOpen?: () => void;
  onTweet: (tweet: Tweet) => void;
  onClose?: () => void;
}
export type TweetFilter = (tweet: Tweet) => boolean;

export const sampledTwitterAgent = async (handlers: Partial<TwitterAgentHandlers>) => {
  const twitterNdjsonHelper = await twitterNdjson('sampled');
  const userFilter: TweetFilter = (tweet: Tweet) => {
    return tweet.user_followers > 100 && tweet.user_following > 100;
  };
  const allHandlers: TwitterAgentHandlers = {
    ...handlers,
    onTweet: twitterNdjsonHelper.addTweet,
  };
  return twitterAgent(allHandlers, [userFilter], monitorSampledAgent, 'sampled');
};

export const filteredTwitterAgent = async (handlers: Partial<TwitterAgentHandlers>) => {
  const twitterNdjsonHelper = await twitterNdjson('filtered');
  const allHandlers: TwitterAgentHandlers = {
    ...handlers,
    onTweet: twitterNdjsonHelper.addTweet,
  };
  return verifyRules().then(() => twitterAgent(allHandlers, [], monitorFilteredAgent, 'filtered'));
};
