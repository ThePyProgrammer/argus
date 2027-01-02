import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { ApplyBar } from '../ApplyBar';
import { usePipelineStore } from '../../../stores/pipelineStore';
import { deserializeGraph } from '../../../utils/pipelineSerializer';
import { NODE_DEFINITIONS } from '../../../utils/nodeDefinitions';

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

it('enables startup for a valid unchanged preset and updates when connections change', () => {
  vi.stubGlobal('fetch', vi.fn(async () => ({ ok: true, json: async () => ({ presets: [] }) })));
  const { nodes, edges } = deserializeGraph({
    nodes: [
      { id: 'sensor', type: 'sensor_rgbd', params: {}, position: { x: 0, y: 0 } },
      { id: 'slam', type: 'slam_icp', params: {}, position: { x: 200, y: 0 } },
      { id: 'viz', type: 'viz_output', params: {}, position: { x: 400, y: 0 } },
    ],
    edges: [
      { source: 'sensor', sourceHandle: 'image_out', target: 'slam', targetHandle: 'image_in' },
      { source: 'slam', sourceHandle: 'cloud_out', target: 'viz', targetHandle: 'cloud_in' },
    ],
  }, NODE_DEFINITIONS);
  usePipelineStore.setState({ nodes, edges, isDirty: false, isApplying: false });
  const onConfigureStart = vi.fn();
  render(<ApplyBar onConfigureStart={onConfigureStart} />);
  const start = screen.getByRole('button', { name: 'Choose scene & start' }) as HTMLButtonElement;
  expect(start.disabled).toBe(false);
  expect(screen.getByText('Pipeline valid')).toBeTruthy();
  fireEvent.click(start);
  expect(onConfigureStart).toHaveBeenCalledOnce();

  act(() => usePipelineStore.setState({ edges: edges.slice(0, 1) }));
  expect(start.disabled).toBe(true);
  expect(screen.getByRole('button', { name: '1 validation error' })).toBeTruthy();

  // React Flow may briefly report a node removed before its incident edges.
  act(() => usePipelineStore.setState({ nodes: nodes.filter(node => node.id !== 'slam'), edges }));
  expect(start.disabled).toBe(true);
  expect(screen.getByRole('button', { name: /validation errors/ })).toBeTruthy();

  act(() => usePipelineStore.setState({ nodes, edges }));
  expect(start.disabled).toBe(false);
  expect(screen.getByText('Pipeline valid')).toBeTruthy();
});
