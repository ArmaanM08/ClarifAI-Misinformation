import create from 'zustand';

interface HistoryEntry {
  id: string;
  timestamp: number;
  title?: string;
  summary?: string;
  raw?: any;
}

interface HistoryState {
  items: HistoryEntry[];
  add: (e: HistoryEntry) => void;
  remove: (id: string) => void;
  clear: () => void;
  loadMore: () => Promise<void>;
}

export const useHistoryStore = create<HistoryState>((set, get) => ({
  items: [],
  add: (e) => set({items: [e, ...get().items]}),
  remove: (id) => set({items: get().items.filter(i => i.id !== id)}),
  clear: () => set({items: []}),
  loadMore: async () => {
    // placeholder for pagination — in a real app you'd fetch from backend
    return;
  }
}));

export default useHistoryStore;
