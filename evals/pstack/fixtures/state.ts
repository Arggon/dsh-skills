type State = {
  loading?: boolean;
  error?: string;
  data?: string[];
  userId?: number;
};

function bad(): State {
  return { loading: true, error: "boom", data: [] };
}

type Event =
  | { kind: "load" }
  | { kind: "success"; rows: string[] }
  | { kind: "failure"; message: string };
