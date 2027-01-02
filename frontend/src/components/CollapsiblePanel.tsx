import { useId, type ReactNode } from 'react';

interface Props {
  title: string;
  label: string;
  side: 'left' | 'right';
  collapsed: boolean;
  onToggle: () => void;
  className?: string;
  children: ReactNode;
}

export default function CollapsiblePanel({ title, label, side, collapsed, onToggle, className = '', children }: Props) {
  const contentId = useId();
  const pointsRight = (side === 'left') === collapsed;
  const action = `${collapsed ? 'Expand' : 'Collapse'} ${label}`;

  return (
    <div className={`collapsible-panel ${className}${collapsed ? ' panel-collapsed' : ''}`}>
      <button className="panel-toggle" onClick={onToggle} aria-label={action} title={action}
        aria-expanded={!collapsed} aria-controls={contentId}>
        {!collapsed && <span>{title}</span>}
        <svg width="14" height="14" viewBox="0 0 16 16" fill="none" aria-hidden="true">
          <path d={pointsRight ? 'M6 3l5 5-5 5' : 'M10 3L5 8l5 5'} stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </button>
      <div id={contentId} className="panel-content" hidden={collapsed}>{children}</div>
    </div>
  );
}
