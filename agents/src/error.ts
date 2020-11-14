export class TESystemError extends Error {
  constructor(message: string) {
    super(message);

    Object.setPrototypeOf(this, TESystemError.prototype);
  }
}

export class TEError extends Error {
  constructor(message: string) {
    super(message);

    Object.setPrototypeOf(this, TEError.prototype);
  }
}

export class DataError extends TEError {
  constructor(message: string) {
    super(message);

    Object.setPrototypeOf(this, DataError.prototype);
  }
}
