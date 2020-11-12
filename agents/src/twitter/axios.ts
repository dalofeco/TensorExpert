import axios from 'axios';
import { TwitterAPI } from '../config/api';

const TwitterAxios = axios.create({
  baseURL: TwitterAPI.base_uri,
  maxRedirects: 1,
  headers: {
    Authorization: `Bearer ${TwitterAPI.bearer_token}`,
  },
});

export default TwitterAxios;
