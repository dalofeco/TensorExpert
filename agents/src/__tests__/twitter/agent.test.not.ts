jest.mock('../../data/ndjson');
jest.mock('../../twitter/monitor');
// eslint-disable-next-line import/first
import twitterAgent from '../../twitter/agent';

describe('agent processes incoming tweets data', () => {
  test('on tweet handler', async () => {
    expect.assertions(5);
    // eslint-disable-next-line no-async-promise-executor
    await new Promise(async (resolve, reject) => {
      let totalTweets = 0;
      const agent = await twitterAgent({
        onEntry: (entry: any) => {
          console.log('ENTRY');
          expect(entry).toBeTruthy();
          totalTweets += 1;
          if (totalTweets >= 5) {
            agent.disconnect();
            resolve();
          }
        },
      });
      const timeout = setTimeout(() => {
        agent.disconnect();
        reject();
      }, 5000);
    });
  });
});
