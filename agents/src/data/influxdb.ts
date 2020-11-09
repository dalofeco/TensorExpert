import { InfluxDB, IPoint } from 'influx';
import { influxHost, influxPort } from '../config/influx';
import { PriceTickEntry } from '../model/crypto';

interface InfluxDBHelper {
  client: InfluxDB;
  addPriceEntry: (entry: PriceTickEntry, currencyPair: string) => Promise<void>;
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

const connect = (db: string): Promise<InfluxDBHelper> => {
  return connectInternal(db).then((client) => ({
    client,
    addPriceEntry: (entry: PriceTickEntry, currencyPair: string): Promise<void> => {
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

export default connect;
