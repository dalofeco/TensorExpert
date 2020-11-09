import coinbaseAgent from '../../crypto/coinbase';
import wait from '../utils/wait';

jest.mock('../../data/influxdb');

describe('coinbase agent', () => {
  test('connects and disconnects to coinbase websocket server', async () => {
    expect.assertions(3);
    let flag = false;
    const onEntry = () => {
      flag = true;
      return Promise.resolve();
    };
    const agent = await coinbaseAgent(onEntry);
    expect(typeof agent.disconnect).toMatch('function');
    expect(agent.disconnect).toBeTruthy();
    await wait(2000);
    expect(flag).toBeTruthy();
    await agent.disconnect();
  });
});
