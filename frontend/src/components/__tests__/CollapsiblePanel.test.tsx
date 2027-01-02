import { useState } from 'react';
import { describe, expect, it } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import CollapsiblePanel from '../CollapsiblePanel';

function Example({ label, side }: { label: string; side: 'left' | 'right' }) {
  const [collapsed, setCollapsed] = useState(false);
  return (
    <CollapsiblePanel title={label} label={label} side={side} collapsed={collapsed} onToggle={() => setCollapsed(value => !value)}>
      <label>Current selection <input defaultValue="robot_b" /></label>
    </CollapsiblePanel>
  );
}

describe('collapsible side panels', () => {
  it.each([{ label: 'node palette', side: 'left' }, { label: 'node inspector', side: 'right' }, { label: 'session sidebar', side: 'right' }] as const)(
    'keeps the $label toggle reachable and preserves its content',
    ({ label, side }) => {
      const { container } = render(<Example label={label} side={side} />);
      const input = screen.getByLabelText('Current selection') as HTMLInputElement;
      fireEvent.change(input, { target: { value: 'robot_c' } });
      const collapse = screen.getByRole('button', { name: `Collapse ${label}` });
      fireEvent.click(collapse);
      const expand = screen.getByRole('button', { name: `Expand ${label}` });
      expect(expand.getAttribute('aria-expanded')).toBe('false');
      expect(container.querySelector('.panel-content')?.hasAttribute('hidden')).toBe(true);
      expect(container.querySelector('.panel-collapsed')).toBeTruthy();
      fireEvent.click(expand);
      expect(screen.getByRole('button', { name: `Collapse ${label}` }).getAttribute('aria-expanded')).toBe('true');
      expect(container.querySelector('.panel-content')?.hasAttribute('hidden')).toBe(false);
      expect(screen.getByLabelText('Current selection')).toBe(input);
      expect(input.value).toBe('robot_c');
    },
  );
});
