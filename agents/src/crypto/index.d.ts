export interface PriceTickEntry {
  time: number;
  price: number;
  amount: number;
  best_bid: number;
  best_ask: number;
  volume_24h: number;
}

export interface BinancePriceTickEntry extends PriceTickEntry {
  best_ask_amount: number;
  best_bid_amount: number;

  price_delta_24h: number;
  price_delta_pct_24h: number;
  weighted_avg_price_24h: number;
  first_price_24h: number;
  open_price_24h: number;
  high_price_24h: number;
  low_price_24h: number;
  base_volume_24h: number;

  stats_open_time: number;
  stats_close_time: number;
  total_trades: number;
}

export interface CoinbasePriceTickEntry extends PriceTickEntry {
  sell_order: boolean;
  volume_30d: number;
}
