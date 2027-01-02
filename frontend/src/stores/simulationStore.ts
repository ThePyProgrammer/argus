import { create } from 'zustand';
import { useRobotStore } from './robotStore';
import { useControlStore } from './controlStore';
import { useDetectorStore } from './detectorStore';
import { useSlamStore } from './slamStore';
import { useMetricsStore } from './metricsStore';
import { useSemanticMapStore } from './semanticMapStore';
import { usePipelineStore } from './pipelineStore';
import type { PlatformMetadata } from '../utils/messageTypes';
export interface SimulationStatus {
  phase: string;
  scene?: string;
  message: string;
  positions?: Record<string, [number, number, number]>;
  headings?: Record<string, number>;
  platforms?: Record<string, PlatformMetadata>;
}
export const useSimulationStore = create<{ status: SimulationStatus; apply: (status: SimulationStatus) => void; resetSession: () => void }>((set, get) => ({
  status: { phase: 'idle', message: '' },
  resetSession: () => {
    useRobotStore.getState().resetSession();
    useMetricsStore.setState({ perRobot: {}, baseline: null, history: {}, viewMode: 'live',
      meshVertices: null, meshFaces: null, meshColors: null, detectionPerRobot: {}, detectionHistory: {}, detectionGtPerRobot: {}, fusedDetections: [] });
    useSemanticMapStore.setState({ objects: {}, currentSimTime: 0 });
    useControlStore.setState({ isRunning: false, isPaused: false, restartPickerOpen: false, placingRobot: null });
    useDetectorStore.setState({ perRobotBackend: {}, isRestarting: false, restartSubsystem: null, stagedParams: {}, stagedLifterParams: {}, error: null, crashMessage: null });
    useSlamStore.setState({ isRestarting: false, stagedParams: {}, error: null, crashMessage: null });
    usePipelineStore.setState((state) => ({
      isApplying: false, lastAppliedConfig: null, nodeStatuses: {}, edgeThroughputs: {},
      nodes: state.nodes.map(node => ({ ...node, data: { ...node.data, status: 'idle' } })),
      edges: state.edges.map(edge => ({ ...edge, data: edge.data ? { ...edge.data, fps: 0 } : undefined })),
    }));
  },
  apply: (status) => {
    const previous = get().status;
    set({ status });
    if (status.phase === 'configuring' && ['stopping', 'ready', 'stopped', 'error', 'loading'].includes(previous.phase)) {
      get().resetSession();
    }
    if (status.phase === 'ready' && previous.phase !== 'ready') {
      useControlStore.setState({ isRunning: true, isPaused: false });
    }
    if (['stopped', 'stopping', 'error'].includes(status.phase)) useControlStore.getState().setRunning(false);
    if (status.phase !== 'loading' || !status.positions) return;
    if (previous.phase === 'loading' && previous.scene === status.scene && JSON.stringify(previous.positions) === JSON.stringify(status.positions) && JSON.stringify(previous.platforms) === JSON.stringify(status.platforms)) return;
    const store = useRobotStore.getState();
    store.setRobotList(Object.keys(status.positions), status.platforms);
    store.setCloudFull([], []);
    for (const [id, position] of Object.entries(status.positions)) {
      store.updatePose(id, position, [], 'initializing', status.headings?.[id] ?? 0);
      store.updateTrajectory(id, [], []);
      store.updateDetections(id, null);
    }
  },
}));
