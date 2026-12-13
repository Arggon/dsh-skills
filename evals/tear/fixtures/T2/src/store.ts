export interface TaskRecord {
  id: string;
  title: string;
  claimedBy?: string;
}

export class MemoryStore {
  tasks: TaskRecord[] = [];
}
