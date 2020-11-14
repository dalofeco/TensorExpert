import flatten from 'flat';
import { InfluxDB, IPoint } from 'influx';
import { influxHost, influxPort } from '../config/influx';
import { PriceTickEntry } from '../crypto';
import { Tweet } from '../twitter';

interface InfluxDBHelper {
  client: InfluxDB;
  addEntry: (...args: any[]) => Promise<void>;
}

interface CryptoInfluxDBHelper extends InfluxDBHelper {
  addEntry: (entry: PriceTickEntry, currencyPair: string) => Promise<void>;
}

interface TwitterInfluxDBHelper extends InfluxDBHelper {
  addEntry: (entry: Tweet) => Promise<void>;
}

const connectInternal = (dbName: string): Promise<InfluxDB> => {
  const client = new InfluxDB({
    host: influxHost,
    port: influxPort,
    database: dbName,
  });

  return client
    .getDatabaseNames()
    .then((names) => (!names.includes(dbName) ? client.createDatabase(dbName) : Promise.resolve()))
    .then(() => client);
};

export const connectCryptoInflux = (db: string): Promise<CryptoInfluxDBHelper> => {
  return connectInternal(db).then((client) => ({
    client,
    addEntry: (entry: PriceTickEntry, currencyPair: string): Promise<void> => {
      // Define relevant info to add to data point
      const entry_values = {
        price: entry.price,
        best_bid: entry.best_bid,
        best_ask: entry.best_ask,
        volume_24h: entry.volume_24h,
      };

      // Define list of points to add
      const points: IPoint[] = [
        {
          measurement: 'ticker',
          tags: { currency_pair: currencyPair.replace('-', '_') },
          fields: entry_values,
        },
      ];

      // Write points and return promise
      return client.writePoints(points);
    },
  }));
};

export const connectTwitterInflux = (db: string): Promise<TwitterInfluxDBHelper> => {
  return connectInternal(db).then((client) => ({
    client,
    addEntry: (entry: Tweet): Promise<void> => {
      // Clean undefined entries
      const cleanedEntry = flatten(entry) as any;
      Object.keys(cleanedEntry).forEach((key) => {
        const value = cleanedEntry[key];
        if (value === undefined) delete cleanedEntry[key];
        else if (Array.isArray(value) && value.length === 0) delete cleanedEntry[key];
      });

      // Define list of points to add
      const points: IPoint[] = [
        {
          measurement: 'tweets',
          tags: {},
          fields: cleanedEntry,
        },
      ];

      // Write points and return promise
      return client.writePoints(points);
    },
  }));
};
