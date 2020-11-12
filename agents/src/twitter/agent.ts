import { Agent, AgentGenerator, AgentHandlers } from '../agent';
import { WinstonModuleLog } from '../config/winston';
import { Tweet } from '.';
import monitorTwitter from './monitor';
import { twitterNdjson } from '../data/ndjson';

// Define module logger
const logger = WinstonModuleLog('twitter.agent');

export type TwitterAgent = Agent;
export type TwitterAgentHandlers = AgentHandlers<Tweet>;

const twitterAgent: AgentGenerator<TwitterAgentHandlers> = async (
  handlers: TwitterAgentHandlers,
): Promise<TwitterAgent> => {
  const twitterNdjsonHelper = twitterNdjson();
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
    if (tweet.user_followers > 100 && tweet.user_following > 100) {
      twitterNdjsonHelper.addEntry(tweet);
      processedTweets += 1;
      intervalProcessedTweets += 1;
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

export default twitterAgent;
