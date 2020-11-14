import { Tweet } from '../../twitter';
import wait from '../utils/wait';

jest.mock('../../data/ndjson');
jest.mock('../../twitter/monitor');

// eslint-disable-next-line import/first
import { twitterAgent } from '../../twitter/agent';

describe('twitter agent', () => {
  test('parse and handle tweets', async () => {
    expect.assertions(1);

    const minProcessed = 5;
    const maxTimeout = 3000;
    jest.setTimeout(maxTimeout + 2000);

    let processed = 0;
    let timeout: NodeJS.Timeout;
    let _disconnect: () => void = () => undefined;

    const disconnect = () => {
      if (timeout) clearTimeout(timeout);
      _disconnect();
      expect(processed).toBeGreaterThanOrEqual(minProcessed);
    };

    const onTweet = (_tweet: Tweet) => {
      processed += 1;
      if (processed >= minProcessed) disconnect();
    };

    const agent = await twitterAgent({ onTweet });
    _disconnect = agent.disconnect;
    timeout = setTimeout(disconnect, maxTimeout);
    while (processed < minProcessed)
      // eslint-disable-next-line no-await-in-loop
      await wait(50);
  });
});
