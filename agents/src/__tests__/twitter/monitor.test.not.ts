import { Tweet } from '../../twitter';
import monitorTwitter from '../../twitter/monitor';
import wait from '../utils/wait';

describe('monitor twitter for keywords and key user activity', () => {
  jest.setTimeout(20000);
  test('gets tweets in live stream', async () => {
    let total = 0;
    const onTweet = (tweet: Tweet) => {
      expect(tweet.text).toBeDefined();
      total += 1;
    };
    const disconnect = await monitorTwitter({ onTweet });
    await wait(10000);
    expect(total).toBeGreaterThan(5);
    await disconnect();
  });
});
