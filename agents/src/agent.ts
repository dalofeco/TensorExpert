import { TEError } from './error';

export interface Agent {
  disconnect: () => Promise<void>;
}

export type AgentGenerator<T = any, U = Agent> = (handlers: T, ...extra: any) => Promise<U>;

/**
 *  Error definitions
 */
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

export class AgentDisconnectError extends AgentError {
  constructor(message: string) {
    super(message);

    Object.setPrototypeOf(this, AgentDisconnectError.prototype);
  }
}
