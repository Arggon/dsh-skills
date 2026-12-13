import { MemoryStore, type TaskRecord } from "./store";

export class TaskService {
  private store: MemoryStore;
  private seq = 0;
  private tail: Promise<void> = Promise.resolve();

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
    const run = this.tail.then(async () => {
      await Promise.resolve();
      const task = this.store.tasks.find((t) => !t.claimedBy);
      if (!task) {
        return null;
      }
      task.claimedBy = worker;
      return { ...task };
    });
    this.tail = run.then(
      () => undefined,
      () => undefined,
    );
    return run;
  }

  async list(): Promise<TaskRecord[]> {
    return this.store.tasks.map((t) => ({ ...t }));
  }
}

export default TaskService;
