import { TEError } from './error';

export interface Agent {
  disconnect: () => Promise<void>;
}

export interface AgentHandlers<T, U = undefined> {
  onOpen?: (...args: any) => void;
  onEntry?: (entry: T, extra?: U) => void;
  onClose?: (...args: any) => void;
  onProgress?: (processed: number, total: number) => void;
}
export type AgentGenerator<T = AgentHandlers<any, any>> = (handlers: T) => Promise<Agent>;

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
