import axios from 'axios';
import { CoinbaseApiConfig } from '../../config/api';

// Define custom axios client for coinbase
const CoinbaseAxios = axios.create({
  baseURL: CoinbaseApiConfig.baseUri,
});

export default CoinbaseAxios;
