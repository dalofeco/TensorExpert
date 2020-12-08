import fs from 'fs';
import path from 'path';
import zlib from 'zlib';
import ndjson from 'ndjson';
import { obj as PumpifyObject } from 'pumpify';
import { path_config } from '../../../config/env';
import { PriceTickEntry } from '../../../crypto';
import cryptoNdjson from '../../../data/ndjson/crypto';

// Define expected values
// const ExchangeDataLibs = ['ticker', 'book'];

const sessionNow = new Date(2010, 11, 1, 5, 0);
const year = sessionNow.getFullYear();
const month = (sessionNow.getMonth() + 1).toString().padStart(2, '0');
const day = sessionNow.getDate().toString().padStart(2, '0');
const sessionName = `session-${year}${month}${day}`;
const sessionPath = path.join(path_config.ndjson_data, sessionName);

describe('crypto ndjson stream', () => {
  beforeEach(() => {
    if (fs.existsSync(sessionPath)) fs.rmdirSync(sessionPath, { recursive: true });
  });

  afterAll(() => {
    if (fs.existsSync(sessionPath)) fs.rmdirSync(sessionPath, { recursive: true });
  });

  test('write 100 price ticks to ndjson', async () => {
    // if (fs.existsSync(sessionPath)) fs.rmdirSync(sessionPath, { recursive: true });
    const samples = 100;
    const exchange = 'exchange';
    const currencyPair = 'BTC-USD';

    const cryptoNdjsonHelper = await cryptoNdjson(exchange);

    // TODO: Find better samples for testing
    for (let i = 0; i < samples; i += 1) {
      const tick: PriceTickEntry = {
        amount: (i + 1) * 0.3,
        time: sessionNow.getTime() + i * 300,
        price: (i + 1) * 500,
        best_ask: (i + 1) / 20,
        best_bid: i + 20394,
        volume_24h: 23,
      };
      // eslint-disable-next-line no-await-in-loop
      await cryptoNdjsonHelper.addTickerEntry(tick, currencyPair);
    }

    // Close stream file to finish writing
    await cryptoNdjsonHelper.close();

    // Define num of assertions
    expect.assertions(samples * 6 + 2);

    // Define paths and validate them
    const exchanges = fs.readdirSync(sessionPath);
    expect(exchanges).toContain(exchange);

    const exchangePath = path.join(sessionPath, exchange);
    const exchangeDataLibs = fs.readdirSync(exchangePath);
    expect(exchangeDataLibs).toContain('ticker');

    const dataLibPath = path.join(exchangePath, 'ticker');
    const datalibFiles = fs.readdirSync(dataLibPath);

    // Validate file contents
    return Promise.all(
      datalibFiles.map((filename: string) => {
        const datalibFilePath = path.join(dataLibPath, filename);
        const ndjsonFileStream = fs.createReadStream(datalibFilePath);
        const gunzip = zlib.createGunzip();

        return new Promise((resolve, reject) => {
          const test_pipeline = new PumpifyObject(ndjsonFileStream, gunzip, ndjson.parse());

          test_pipeline.on('data', (data) => {
            expect(data.amount).toBeGreaterThan(0);
            expect(data.time).toBeGreaterThanOrEqual(sessionNow.getTime());
            expect(data.price).toBeGreaterThanOrEqual(500);
            expect(data.best_ask).toBeGreaterThan(0);
            expect(data.best_bid).toBeGreaterThan(20000);
            expect(data.volume_24h).toBe(23);
          });

          test_pipeline.on('error', (err) => {
            reject(err);
          });

          test_pipeline.on('end', () => {
            resolve();
          });
        });
      }),
    );
  });
});
