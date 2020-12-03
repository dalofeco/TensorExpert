import { Tweet } from '..';
import { TwitterAgentHandlers } from '../agent';

const mockSubscription = jest.fn().mockImplementation(({ onTweet, onClose, onOpen }: TwitterAgentHandlers) => {
  let count = 0;
  if (onOpen) onOpen();
  const interval = setInterval(() => {
    const tweet: Tweet = {
      id: 'neioangiea',
      text: 'dididodo',
      created_at: new Date(Date.now() - 3248 * count).toISOString(),
      user_verified: false,
      rules: ['cool-rule'],
      user_tweets: count * 2,
      user_followers: count + 23,
      user_following: count + 39,
      user_listed: 0,
      user_id: 'nfeujanfliea',
      user_name: 'oaneraiongf',
      username: 'turealtwitterboi',
    };
    if (onTweet) onTweet(tweet);
    count += 1;
  }, 100);

  const disconnect = () => {
    clearInterval(interval);
    if (onClose) onClose();
    return Promise.resolve();
  };

  return disconnect;
});

export const monitorFilteredAgent = mockSubscription;
export const monitorSampledAgent = mockSubscription;
