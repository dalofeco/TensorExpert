import { getCoinbaseProducts } from '../../../crypto/coinbase/products';
import { CurrencyPairs } from '../../../crypto/crypto';

describe('coinbase products api', () => {
  test('fetch and cross-reference available products', () => {
    return getCoinbaseProducts().then((products) => {
      expect(products).toBeTruthy();
      expect(products.length).toBeGreaterThan(5);
      const supportedProducts = Object.values(CurrencyPairs);
      products.forEach((product) => {
        expect(supportedProducts.includes(product)).toBeTruthy();
      });
    });
  });
});
