import { TEError } from '../error';

// eslint-disable-next-line import/prefer-default-export
export class ApiError extends TEError {
  constructor(message: string) {
    super(message);

    Object.setPrototypeOf(this, ApiError.prototype);
  }
}
