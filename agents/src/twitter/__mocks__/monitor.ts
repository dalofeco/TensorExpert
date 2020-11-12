import { Tweet } from '..';
import { TwitterAgentHandlers } from '../agent';

export default jest.fn().mockImplementation(({ onEntry, onClose, onOpen }: TwitterAgentHandlers) => {
  let count = 0;
  if (onOpen) onOpen();
  const interval = setInterval(() => {
    if (count > 10) {
      if (count === 10) {
        clearInterval(interval);
        if (onClose) onClose();
      }
    } else {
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
      if (onEntry) onEntry(tweet);
    }
    count += 1;
  }, 200);

  return () => Promise.resolve();
});
