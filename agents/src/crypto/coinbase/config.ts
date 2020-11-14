/* eslint-disable import/prefer-default-export */
export const CoinbaseEndpoints = {
  products: '/products',
  orderBook: (pid: string) => `/products/${pid}/book`,
  channels: {
    ticker: 'ticker',
    full: 'full',
  },
};
