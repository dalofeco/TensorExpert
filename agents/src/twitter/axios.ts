import axios from 'axios';
import { TwitterApiConfig } from '../config/api';

const TwitterAxios = (token: string) =>
  axios.create({
    baseURL: TwitterApiConfig.baseUri,
    maxRedirects: 1,
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });

export default TwitterAxios;
