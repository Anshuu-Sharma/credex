import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface EntityState {
  entityId: number | null;
  entityName: string;
  currentStage: number; // 1=onboarding, 2=ingestion, 3=extraction, 4=analysis
  setEntity: (id: number, name: string) => void;
  setStage: (stage: number) => void;
  reset: () => void;
}

export const useEntityStore = create<EntityState>()(
  persist(
    (set) => ({
      entityId: null,
      entityName: '',
      currentStage: 1,
      setEntity: (id, name) => set({ entityId: id, entityName: name }),
      setStage: (stage) => set({ currentStage: stage }),
      reset: () => set({ entityId: null, entityName: '', currentStage: 1 }),
    }),
    {
      name: 'credex-entity',
      partialize: (state) => ({
        entityId: state.entityId,
        entityName: state.entityName,
        currentStage: state.currentStage,
      }),
    }
  )
);

interface DocumentState {
  documents: any[];
  setDocuments: (docs: any[]) => void;
  addDocument: (doc: any) => void;
  updateDocument: (id: number, updates: any) => void;
  removeDocument: (id: number) => void;
}

export const useDocumentStore = create<DocumentState>((set) => ({
  documents: [],
  setDocuments: (docs) => set({ documents: docs }),
  addDocument: (doc) => set((s) => ({ documents: [...s.documents, doc] })),
  updateDocument: (id, updates) => set((s) => ({
    documents: s.documents.map((d) => (d.id === id ? { ...d, ...updates } : d)),
  })),
  removeDocument: (id) => set((s) => ({ documents: s.documents.filter((d) => d.id !== id) })),
}));

interface ExtractionState {
  extractions: any[];
  schemas: any[];
  setExtractions: (data: any[]) => void;
  setSchemas: (data: any[]) => void;
}

export const useExtractionStore = create<ExtractionState>((set) => ({
  extractions: [],
  schemas: [],
  setExtractions: (data) => set({ extractions: data }),
  setSchemas: (data) => set({ schemas: data }),
}));

interface AnalysisState {
  research: any[];
  crossVerification: any[];
  creditScore: any | null;
  swot: any | null;
  setResearch: (data: any[]) => void;
  setCrossVerification: (data: any[]) => void;
  setCreditScore: (data: any) => void;
  setSWOT: (data: any) => void;
}

export const useAnalysisStore = create<AnalysisState>((set) => ({
  research: [],
  crossVerification: [],
  creditScore: null,
  swot: null,
  setResearch: (data) => set({ research: data }),
  setCrossVerification: (data) => set({ crossVerification: data }),
  setCreditScore: (data) => set({ creditScore: data }),
  setSWOT: (data) => set({ swot: data }),
}));
