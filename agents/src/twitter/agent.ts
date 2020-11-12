import { Agent, AgentGenerator, AgentHandlers } from '../agent';
import { WinstonModuleLog } from '../config/winston';
import { Tweet } from '.';
import { connectTwitterInflux } from '../data/influxdb';
import { twitterDatabase } from '../config/influx';
import monitorTwitter from './monitor';

// Define module logger
const logger = WinstonModuleLog('twitter.agent');

type TwitterAgent = Agent;
type TwitterAgentHandlers = AgentHandlers<Tweet>;

const twitterAgent: AgentGenerator<TwitterAgentHandlers> = async (
  handlers: TwitterAgentHandlers,
): Promise<TwitterAgent> => {
  const twitterInflux = await connectTwitterInflux(twitterDatabase);
  let processedTweets = 0;

  const interval = 5000;
  const progressInterval = setTimeout(() => {
    logger.info(`Processed ${processedTweets} tweets in the last ${interval / 1000} seconds`);
  }, interval);

  const onTweet = (tweet: Tweet): Promise<void> => {
    if (tweet.user_followers > 100 && tweet.user_following > 100) {
      return twitterInflux.addEntry(tweet).then(() => {
        processedTweets += 1;
      });
    }
    return Promise.resolve();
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
