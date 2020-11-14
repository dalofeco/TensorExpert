/* eslint-disable import/prefer-default-export */

import { CurrencyPairs } from '../crypto';
import CoinbaseAxios from './axios';
import { CoinbaseEndpoints } from './config';

/**
 * Get coinbase products (currency pairs) from API
 * @returns {Promise<string[]>} product id's in local TE format
 */
export const getCoinbaseProducts = (): Promise<string[]> => {
  return CoinbaseAxios.get(CoinbaseEndpoints.products)
    .then((res) => res.data)
    .then((products) => products.map((p: any) => p.id))
    .then((productIds: string[]) => productIds.filter((pid) => Object.values(CurrencyPairs).includes(pid)));
};
