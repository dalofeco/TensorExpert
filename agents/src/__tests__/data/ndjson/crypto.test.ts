import fs from 'fs';
import path from 'path';
import { path_config } from '../../../config/env';
import { PriceTickEntry } from '../../../crypto';
import cryptoNdjson from '../../../data/ndjson/crypto';

// Define expected values
// const ExchangeDataLibs = ['ticker', 'book'];

describe('crypto ndjson stream', () => {
  test('write 100 price ticks to ndjson', async () => {
    const samples = 100;
    const exchange = 'exchange';
    const currencyPair = 'BTC-USD';

    const sessionNow = new Date(2020, 11, 1, 5, 0);
    const year = sessionNow.getFullYear();
    const month = (sessionNow.getMonth() + 1).toString().padStart(2, '0');
    const day = sessionNow.getDate().toString().padStart(2, '0');
    const sessionName = `session-${year}${month}${day}`;
    const cryptoNdjsonHelper = await cryptoNdjson(exchange);

    // TODO: Find better samples for testing
    for (let i = 0; i < samples; i += 1) {
      const tick: PriceTickEntry = {
        amount: i * 0.3,
        time: sessionNow.getTime() + i * 300,
        price: i * 500,
        best_ask: i / 20,
        best_bid: i + 20394,
        volume_24h: 23,
      };
      // eslint-disable-next-line no-await-in-loop
      await cryptoNdjsonHelper.addTickerEntry(tick, currencyPair);
    }

    // await wait(10 * samples); // 10 ms per sample

    await cryptoNdjsonHelper.close();

    const sessionPath = path.join(path_config.ndjson_data, sessionName);
    const exchanges = fs.readdirSync(sessionPath);
    expect(exchanges).toContain(exchange);

    const exchangePath = path.join(sessionPath, exchange);
    const exchangeDataLibs = fs.readdirSync(exchangePath);
    expect(exchangeDataLibs).toContain('ticker');

    const dataLibPath = path.join(exchangePath, 'ticker');
    const datalibFiles = fs.readdirSync(dataLibPath);

    return datalibFiles.map((filename: string) => {
      const datalibFilePath = path.join(dataLibPath, filename);
      const file = fs.openSync(datalibFilePath, 'r');
      const content = file.toString();
      expect(content).toBeTruthy();
      content.split('\n').forEach((line) => JSON.parse(line));
      return Promise.resolve();
    });
  });
});
