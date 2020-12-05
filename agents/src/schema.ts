export interface Order {
  price: number;
  size: number;
  id: string;
}

export interface OrderBook {
  time: number;
  sequence: number;
  bids: Order[];
  asks: Order[];
}
