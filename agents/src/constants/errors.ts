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

export class InvalidDataError extends TEError {
  constructor(message: string) {
    super(message);

    Object.setPrototypeOf(this, InvalidDataError.prototype);
  }
}

// AGENTS
export class AgentError extends TEError {
  constructor(message: string) {
    super(message);

    Object.setPrototypeOf(this, AgentError.prototype);
  }
}

export class AgentMessageError extends AgentError {
  rawMessage: string;

  constructor(message: string, rawMessage: any) {
    super(message);
    this.rawMessage = JSON.stringify(rawMessage, null, 2);
    Object.setPrototypeOf(this, AgentMessageError.prototype);
  }

  toString() {
    return `${this.message} - ${this.rawMessage}`;
  }
}
