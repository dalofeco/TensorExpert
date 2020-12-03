import { Tweet } from '../../twitter';
import { monitorSampledAgent } from '../../twitter/monitor';
import wait from '../utils/wait';

describe('monitor twitter for keywords and key user activity', () => {
  jest.setTimeout(10000);
  test('gets tweets in live stream', async () => {
    let total = 0;
    const onTweet = (tweet: Tweet) => {
      expect(tweet.text).toBeDefined();
      total += 1;
    };
    const disconnect = await monitorSampledAgent({ onTweet });
    await wait(5000);
    expect(total).toBeGreaterThan(5);
    await disconnect();
  });
});
