export const connectCryptoInflux = jest.fn().mockResolvedValue(
  Promise.resolve({
    client: null,
    addEntry: (_entry: any, _currencyPair: any): Promise<void> => {
      return Promise.resolve();
    },
  }),
);

export const connectTwitterInflux = jest.fn().mockResolvedValue(
  Promise.resolve({
    client: null,
    addEntry: (_entry: any, _currencyPair: any): Promise<void> => {
      return Promise.resolve();
    },
  }),
);
