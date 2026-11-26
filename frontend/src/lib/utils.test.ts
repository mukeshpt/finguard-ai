import { describe, expect, it } from 'vitest';
import { getSpanStyleMeta, getVerdictMeta } from './utils';

describe('FinGuard UI verdict and span metadata helpers', () => {
  it('provides accessible labels and classes for every verdict type', () => {
    expect(getVerdictMeta('Verified').label).toBe('Verified');
    expect(getVerdictMeta('Factually False').label).toBe('Factually False');
    expect(getVerdictMeta('Insufficient Evidence').label).toBe('Insufficient Evidence');
    expect(getVerdictMeta('Outdated').label).toBe('Outdated');
  });

  it('provides distinct span highlight metadata for accurate vs inaccurate fragments', () => {
    const acc = getSpanStyleMeta('verified');
    const inacc = getSpanStyleMeta('inaccurate');
    expect(acc.shortTag).toBe('Accurate');
    expect(inacc.shortTag).toBe('Inaccurate');
    expect(acc.highlightClass).not.toBe(inacc.highlightClass);
  });
});
