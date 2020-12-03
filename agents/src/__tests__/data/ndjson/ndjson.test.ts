/* eslint-disable import/first */
import fs from 'fs';
import path from 'path';
import cryptoNdjson from '../../../data/ndjson/crypto';
import { PriceTickEntry } from '../../../crypto';
import { path_config } from '../../../config/env';

// Define expected values
const ExchangeDataLibs = ['ticker', 'book'];

describe('ndjson file format', () => {
  test('write 100 price ticks to ndjson file', async () => {
    const samples = 100;
    const exchange = 'test';
    const currencyPair = 'BTC-USD';

    const cryptoNdjsonHelper = await cryptoNdjson(exchange);

    // TODO: Find better samples for testing
    for (let i = 0; i < samples; i += 1) {
      const tick: PriceTickEntry = {
        amount: i * 0.3,
        time: Date.now() - i * 3000,
        price: i * 500,
        best_ask: i / 20,
        best_bid: i + 20394,
        volume_24h: 23,
      };
      cryptoNdjsonHelper.addTickerEntry(tick, currencyPair);
    }

    await cryptoNdjsonHelper.close();

    const sessionPath = path.join(path_config.ndjson_data, cryptoNdjsonHelper.name);
    const exchanges = fs.readdirSync(sessionPath);
    expect(exchanges).toContain(exchange);

    const exchangePath = path.join(sessionPath, exchange);
    const exchangeDataLibs = fs.readdirSync(exchangePath);
    return ExchangeDataLibs.map((dataLib) => {
      expect(exchangeDataLibs).toContain(dataLib);

      const dataLibPath = path.join(exchangePath, dataLib);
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
});
