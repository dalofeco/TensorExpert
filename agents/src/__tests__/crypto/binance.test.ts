import binanceAgent from '../../crypto/binance';
import wait from '../utils/wait';

jest.mock('../../data/influxdb');

describe('binance agent', () => {
  test('connects and disconnects to binance websocket server', async () => {
    expect.assertions(3);
    let flag = false;
    const onEntry = () => {
      flag = true;
      return Promise.resolve();
    };
    const agent = await binanceAgent(onEntry);
    expect(typeof agent.disconnect).toMatch('function');
    expect(agent.disconnect).toBeTruthy();
    await wait(2000);
    expect(flag).toBeTruthy();
    await agent.disconnect();
  });
});
