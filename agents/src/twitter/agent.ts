import { Agent, AgentGenerator } from '../agent';
import { WinstonModuleLog } from '../config/winston';
import { Tweet } from '.';
import { monitorFilteredAgent, monitorSampledAgent } from './monitor';
import twitterNdjson from '../data/ndjson/twitter';
import { verifyRules } from './rules';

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
  // Define module logger
  const logger = WinstonModuleLog(`twitter.agent.${typeTag}`);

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

  const disconnectTwitter = await monitor({
    onTweet,
    onOpen: handlers.onOpen,
    onClose: handlers.onClose,
  });

  const disconnect = (): Promise<void> => {
    if (progressInterval) clearInterval(progressInterval);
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

export const sampledTwitterAgent = (handlers: TwitterAgentHandlers) => {
  const twitterNdjsonHelper = twitterNdjson('sampled');
  const userFilter: TweetFilter = (tweet: Tweet) => {
    return tweet.user_followers > 100 && tweet.user_following > 100;
  };
  const allHandlers: TwitterAgentHandlers = {
    ...handlers,
    onTweet: twitterNdjsonHelper.addTweet,
  };
  return twitterAgent(allHandlers, [userFilter], monitorSampledAgent, 'sampled');
};

export const filteredTwitterAgent = (handlers: TwitterAgentHandlers) => {
  const twitterNdjsonHelper = twitterNdjson('filtered');
  const allHandlers: TwitterAgentHandlers = {
    ...handlers,
    onTweet: twitterNdjsonHelper.addTweet,
  };
  return verifyRules().then(() => twitterAgent(allHandlers, [], monitorFilteredAgent, 'filtered'));
};
