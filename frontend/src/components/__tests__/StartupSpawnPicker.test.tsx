import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import StartupSpawnPicker from '../StartupSpawnPicker';
import WorkspaceHeader from '../WorkspaceHeader';
import { useControlStore } from '../../stores/controlStore';

vi.mock('three', async (original) => ({
  ...await original<typeof import('three')>(),
  WebGLRenderer: class { constructor() { throw new Error('No WebGL in test'); } },
}));
const setup = { scene: 'office', robot_ids: ['robot_a'], defaults: { robot_a: [2, 3] } };
beforeEach(() => {
  useControlStore.setState({ restartPickerOpen: false, connected: true });
  vi.stubGlobal('fetch', vi.fn(async (url: string, init?: RequestInit) => ({
    ok: true, json: async () => init?.method === 'POST' ? {} : url.endsWith('/restart') ? setup : { awaiting_selection: false },
  })));
});
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

it('opens the map from the header and cancels without restarting', async () => {
  render(<><WorkspaceHeader /><StartupSpawnPicker /></>);
  fireEvent.click(screen.getByRole('button', { name: 'Restart' }));
  await screen.findByText('Choose restart positions');
  expect((screen.getByRole('button', { name: 'Restart simulation' }) as HTMLButtonElement).disabled).toBe(true);
  fireEvent.click(screen.getByRole('button', { name: 'Cancel' }));
  await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull());
  expect(vi.mocked(fetch).mock.calls.some(([, init]) => init?.method === 'POST')).toBe(false);
});

it('submits restart positions only after confirmation', async () => {
  useControlStore.setState({ restartPickerOpen: true });
  render(<StartupSpawnPicker />);
  fireEvent.click(await screen.findByRole('button', { name: 'Use default positions' }));
  await waitFor(() => expect(fetch).toHaveBeenCalledWith('/api/spawn/restart', expect.objectContaining({
    method: 'POST', body: JSON.stringify({ positions: setup.defaults, scene: setup.scene }),
  })));
  await waitFor(() => expect(screen.queryByRole('dialog')).toBeNull());
});

it('changes the selected scene before submitting startup positions', async () => {
  const scenes = [{ id: 'flat', name: 'Open floor', description: 'Test floor', source: 'Argus' }, { id: 'gym', name: 'Gym', description: 'Exercise equipment', source: 'mujoco-scene-editor' }];
  vi.stubGlobal('fetch', vi.fn(async (url: string, init?: RequestInit) => ({ ok: true, json: async () => init?.method === 'POST' ? {} : { ...setup, awaiting_selection: true, scene: url.includes('scene=gym') ? 'gym' : 'flat', scenes } })));
  render(<StartupSpawnPicker />);
  fireEvent.click(await screen.findByRole('button', { name: /Gym/ }));
  await waitFor(() => expect(screen.getByRole('button', { name: /Gym/ }).getAttribute('aria-pressed')).toBe('true'));
  fireEvent.click(screen.getByRole('button', { name: 'Use default positions' }));
  await waitFor(() => expect(fetch).toHaveBeenCalledWith('/api/spawn', expect.objectContaining({ method: 'POST', body: JSON.stringify({ positions: setup.defaults, scene: 'gym' }) })));
});

it('waits for a pipeline and starts only after explicit placement confirmation', async () => {
  const pipeline = { nodes: [{ id: 'viz', type: 'viz_output', params: {}, position: { x: 0, y: 0 } }], edges: [] };
  vi.stubGlobal('fetch', vi.fn(async (_url: string, init?: RequestInit) => ({
    ok: true, json: async () => init?.method === 'POST' ? {} : { ...setup, awaiting_selection: true, requires_pipeline: true },
  })));
  const { rerender } = render(<StartupSpawnPicker />);
  await waitFor(() => expect(fetch).toHaveBeenCalled());
  expect(screen.queryByRole('dialog')).toBeNull();
  rerender(<StartupSpawnPicker pipeline={pipeline} />);
  await screen.findByText('Choose starting positions');
  fireEvent.click(screen.getByRole('button', { name: 'Use default positions' }));
  expect(vi.mocked(fetch).mock.calls.some(([, init]) => init?.method === 'POST')).toBe(false);
  fireEvent.click(screen.getByLabelText('Keep robots stationary'));
  fireEvent.click(screen.getByRole('button', { name: 'Start simulation' }));
  await waitFor(() => expect(fetch).toHaveBeenCalledWith('/api/spawn', expect.objectContaining({
    method: 'POST', body: JSON.stringify({ positions: setup.defaults, scene: setup.scene, pipeline, freeze_motion: true }),
  })));
});

it('previews the chosen fleet and submits simulation settings only on Start', async () => {
  const pipeline = { nodes: [{ id: 'viz', type: 'viz_output', params: {}, position: { x: 0, y: 0 } }], edges: [] };
  const simulation = { robot_count: 1, platform: 'go2', x2_model_dir: 'models/agibot_x2', x2_controller: null, boot_phase_steps: 200, max_steps: 0, voxel_resolution: .1, rescan_distance: 2 };
  vi.stubGlobal('fetch', vi.fn(async (url: string, init?: RequestInit) => ({
    ok: true, json: async () => {
      if (url === '/api/spawn/preview') {
        const data = JSON.parse(init!.body as string);
        return { ...setup, awaiting_selection: true, requires_pipeline: true, scene: data.scene,
          simulation: data.simulation, robot_ids: ['robot_a', 'robot_b', 'robot_c'], defaults: { robot_a: [0, 0], robot_b: [5, 0], robot_c: [10, 0] } };
      }
      return init?.method === 'POST' ? {} : { ...setup, awaiting_selection: true, requires_pipeline: true, simulation };
    },
  })));
  render(<StartupSpawnPicker pipeline={pipeline} />);
  fireEvent.change(await screen.findByLabelText('Robot count'), { target: { value: '3' } });
  fireEvent.change(screen.getByLabelText('Robot platform'), { target: { value: 'agibot_x2' } });
  expect((screen.getByRole('button', { name: 'Start simulation' }) as HTMLButtonElement).disabled).toBe(true);
  fireEvent.change(screen.getByLabelText('X2 model directory'), { target: { value: 'custom/x2' } });
  fireEvent.click(screen.getByRole('button', { name: 'Update placement' }));
  await screen.findByRole('button', { name: /robot_c/ });
  fireEvent.change(screen.getByLabelText('Boot steps'), { target: { value: '15' } });
  fireEvent.click(screen.getByRole('button', { name: 'Start simulation' }));
  await waitFor(() => expect(fetch).toHaveBeenCalledWith('/api/spawn', expect.objectContaining({
    method: 'POST', body: JSON.stringify({ positions: { robot_a: [0, 0], robot_b: [5, 0], robot_c: [10, 0] }, scene: setup.scene, pipeline, freeze_motion: false,
      simulation: { ...simulation, robot_count: 3, platform: 'agibot_x2', x2_model_dir: 'custom/x2', boot_phase_steps: 15 } }),
  })));
});
