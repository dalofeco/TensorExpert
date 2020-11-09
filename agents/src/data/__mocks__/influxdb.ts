export default jest.fn().mockResolvedValue({
  client: null,
  addPriceEntry: (_entry: any, _currencyPair: any): Promise<void> => {
    return Promise.resolve();
  },
});
