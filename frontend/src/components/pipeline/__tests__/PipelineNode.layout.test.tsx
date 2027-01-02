import { describe, it, expect, vi } from 'vitest';
import { render } from '@testing-library/react';
import type { NodeProps } from '@xyflow/react';
import { PipelineNodeComponent } from '../PipelineNode';
import { buildNodeData } from '../../../utils/nodeDefinitions';

vi.mock('@xyflow/react', async (importOriginal) => ({
  ...await importOriginal<typeof import('@xyflow/react')>(),
  Handle: ({ id, type }: { id: string; type: string }) => <span data-port={id} data-type={type} />,
}));

describe('pipeline node layout', () => {
  it.each(['sensor_rgbd', 'merger_generic', 'detector_generic', 'filter_voxel_downsample', 'viz_output'])(
    'keeps every port in a normal-flow row for %s',
    (definition) => {
      const data = buildNodeData(definition);
      const props = { id: definition, data, selected: false } as unknown as NodeProps;
      const { container } = render(<PipelineNodeComponent {...props} />);
      const body = container.querySelector('.pipeline-node-body')!;
      const rows = [...body.querySelectorAll('.pipeline-port-row')];
      expect(rows).toHaveLength(Math.max(data.inputs.length, data.outputs.length));
      for (const [index, row] of rows.entries()) {
        expect(row.querySelector('[data-type="target"]')?.getAttribute('data-port')).toBe(data.inputs[index]?.id);
        expect(row.querySelector('[data-type="source"]')?.getAttribute('data-port')).toBe(data.outputs[index]?.id);
        expect(row.textContent).toBe(`${data.inputs[index]?.label ?? ''}${data.outputs[index]?.label ?? ''}`);
      }
      expect(container.textContent).toContain(data.label);
      expect(container.textContent).not.toMatch(/\p{Extended_Pictographic}/u);
      if (definition === 'filter_voxel_downsample') {
        expect(body.lastElementChild?.classList.contains('pipeline-node-params')).toBe(true);
        expect(body.textContent).toContain('Live');
      }
    },
  );
});
