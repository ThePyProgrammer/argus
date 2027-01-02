/**
 * Plan 07-06 target — DET-PIPELINE-02 port colors + shapes extension.
 * Depends on Plan 07-07 running first (same wave) to populate PORT_COLORS,
 * PORT_SHAPES, CATEGORY_COLORS maps. TypeScript's strict Record<> typing
 * enforces this ordering at compile time.
 */
import { describe, it, expect } from 'vitest';
import { PORT_COLORS, PORT_SHAPES, CATEGORY_COLORS } from '../nodeDefinitions';
import themeCss from '../../App.css?raw';

describe('PORT_COLORS extension (Plan 07-06 + 07-07)', () => {
  it('maps Detections2D to coral #ff8a65', () => {
    expect(PORT_COLORS.Detections2D).toBe('#ff8a65');
  });

  it('maps Detections3D to pink #ec407a', () => {
    expect(PORT_COLORS.Detections3D).toBe('#ec407a');
  });

  it('maps Tracks to teal #26a69a', () => {
    expect(PORT_COLORS.Tracks).toBe('#26a69a');
  });

  it('maps all three new port types to circle shape', () => {
    expect(PORT_SHAPES.Detections2D).toBe('circle');
    expect(PORT_SHAPES.Detections3D).toBe('circle');
    expect(PORT_SHAPES.Tracks).toBe('circle');
  });

  it('maps perception category to the muted indigo header', () => {
    expect(CATEGORY_COLORS.perception).toBe('#4b4678');
  });
});

function luminance(hex: string): number {
  const channels = [1, 3, 5].map(offset => parseInt(hex.slice(offset, offset + 2), 16) / 255)
    .map(value => value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4);
  return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2];
}

function contrast(first: string, second: string): number {
  const a = luminance(first);
  const b = luminance(second);
  return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
}

function token(name: string): string {
  const match = themeCss.match(new RegExp(`--${name}:\\s*(#[0-9a-f]{6})\\b`, 'i'));
  if (!match) throw new Error(`Missing theme colour: ${name}`);
  return match[1];
}

describe('dark theme contrast', () => {
  it('keeps normal text above 4.5:1 on shared surfaces', () => {
    for (const surface of ['surface', 'surface-raised', 'surface-inset', 'surface-hover', 'accent-wash', 'canvas']) {
      for (const foreground of ['ink', 'muted', 'accent', 'success', 'danger', 'warning']) {
        expect(contrast(token(foreground), token(surface)), `${foreground} on ${surface}`).toBeGreaterThanOrEqual(4.5);
      }
    }
  });

  it('keeps primary, alert and category header text readable', () => {
    expect(contrast('#ffffff', token('button-primary'))).toBeGreaterThanOrEqual(4.5);
    for (const background of ['accent', 'danger', 'warning']) {
      expect(contrast(token('surface-inset'), token(background))).toBeGreaterThanOrEqual(4.5);
    }
    for (const background of Object.values(CATEGORY_COLORS)) {
      expect(contrast('#ffffff', background)).toBeGreaterThanOrEqual(4.5);
    }
  });
});
