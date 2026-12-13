import { MemoryStore, type TaskRecord } from "./store";

export class TaskService {
  private store: MemoryStore;
  private seq = 0;

  constructor(store?: MemoryStore) {
    this.store = store ?? new MemoryStore();
  }

  async create(title: string): Promise<TaskRecord> {
    const task: TaskRecord = { id: title + "#" + this.seq, title };
    this.seq += 1;
    this.store.tasks.push(task);
    return { ...task };
  }

  async claimNext(worker: string): Promise<TaskRecord | null> {
    const task = this.store.tasks.find((t) => !t.claimedBy);
    await new Promise((resolve) => setTimeout(resolve, 0));
    await Promise.resolve();
    if (!task) {
      return null;
    }
    task.claimedBy = worker;
    return { ...task };
  }

  async list(): Promise<TaskRecord[]> {
    return this.store.tasks.map((t) => ({ ...t }));
  }
}

export default TaskService;
