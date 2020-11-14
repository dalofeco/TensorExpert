import axios from 'axios';
import { TwitterApiConfig } from '../config/api';

const TwitterAxios = axios.create({
  baseURL: TwitterApiConfig.baseUri,
  maxRedirects: 1,
  headers: {
    Authorization: `Bearer ${TwitterApiConfig.bearerToken}`,
  },
});

export default TwitterAxios;
