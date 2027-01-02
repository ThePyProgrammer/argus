import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import SimulationStatus from '../SimulationStatus';
import { useSimulationStore } from '../../stores/simulationStore';
import { useRobotStore } from '../../stores/robotStore';
import { useControlStore } from '../../stores/controlStore';
import { useMetricsStore } from '../../stores/metricsStore';
import { useSemanticMapStore } from '../../stores/semanticMapStore';
import { usePipelineStore } from '../../stores/pipelineStore';
import WorkspaceHeader from '../WorkspaceHeader';
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
const loading = { phase: 'loading', message: 'Starting MuJoCo', positions: { robot_a: [1, 2, .3] as [number, number, number], robot_b: [3, 4, .3] as [number, number, number] }, headings: { robot_a: 0, robot_b: Math.PI } };
it('previews confirmed poses and clears the warning only on server readiness', async () => {
  useSimulationStore.setState({ status: { phase: 'idle', message: '' } });
  vi.stubGlobal('fetch', vi.fn(async () => ({ ok: true, json: async () => loading })));
  render(<SimulationStatus />);
  await screen.findByText('Starting MuJoCo');
  expect(useRobotStore.getState().robots.get('robot_b')?.position).toEqual([3, 4, .3]);
  expect(useRobotStore.getState().robots.get('robot_b')?.bodyYaw).toBe(Math.PI);
  act(() => useSimulationStore.getState().apply({ ...loading, phase: 'ready' }));
  await waitFor(() => expect(screen.queryByRole('status')).toBeNull());
});
it('shows initialization failures instead of an endless loading spinner', async () => {
  vi.stubGlobal('fetch', vi.fn(async () => ({ ok: true, json: async () => ({ phase: 'error', message: 'Camera initialization failed' }) })));
  render(<SimulationStatus />);
  expect(await screen.findByRole('alert')).toBeTruthy();
  await screen.findByText('Camera initialization failed');
});

it('requests a new simulation only after confirmation and disables it while stopping', async () => {
  useControlStore.setState({ connected: true });
  useSimulationStore.setState({ status: { phase: 'ready', message: 'Ready' } });
  vi.stubGlobal('fetch', vi.fn(async () => ({ ok: true, json: async () => ({ status: { phase: 'stopping', message: 'Stopping' } }) })));
  render(<WorkspaceHeader />);
  fireEvent.click(screen.getByRole('button', { name: 'New simulation' }));
  expect(fetch).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole('button', { name: 'Cancel' }));
  expect(fetch).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole('button', { name: 'New simulation' }));
  fireEvent.click(screen.getByRole('button', { name: 'Stop & configure' }));
  await waitFor(() => expect(fetch).toHaveBeenCalledWith('/api/spawn/new', { method: 'POST' }));
  await waitFor(() => expect((screen.getByRole('button', { name: 'New simulation' }) as HTMLButtonElement).disabled).toBe(true));
});

it('clears prior run telemetry and preserves the graph for new configuration', () => {
  useSimulationStore.setState({ status: { phase: 'stopping', message: 'Stopping' } });
  useRobotStore.getState().setRobotList(['robot_a']);
  useRobotStore.setState({ pointCloudPositions: [[1, 2, 3]], totalCoverage: 25, elapsed: 40 });
  useRobotStore.getState().setSensorCloud([[4, 5, 6]], [[200, 100, 0]]);
  expect(useRobotStore.getState().pointCloudPositions).toEqual([[1, 2, 3]]);
  useMetricsStore.setState({ baseline: {}, fusedDetections: [], meshVertices: [[1, 2, 3]] });
  useSemanticMapStore.setState({ currentSimTime: 40 });
  usePipelineStore.getState().addNode('sensor_rgbd', { x: 0, y: 0 });
  const nodes = usePipelineStore.getState().nodes.map(node => node.id);
  useSimulationStore.getState().apply({ phase: 'configuring', message: 'Configure your next simulation' });
  expect(useRobotStore.getState().robots.size).toBe(0);
  expect(useRobotStore.getState().elapsed).toBe(0);
  expect(useRobotStore.getState().pointCloudPositions).toEqual([]);
  expect(useRobotStore.getState().sensorCloudPositions).toEqual([]);
  expect(useRobotStore.getState().sensorCloudColors).toEqual([]);
  expect(useMetricsStore.getState().baseline).toBeNull();
  expect(useMetricsStore.getState().meshVertices).toBeNull();
  expect(useSemanticMapStore.getState().currentSimTime).toBe(0);
  expect(usePipelineStore.getState().nodes.map(node => node.id)).toEqual(nodes);
});
