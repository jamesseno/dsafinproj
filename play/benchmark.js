import { compareSorts } from './algorithms.js';

self.onmessage = () => {
  try {
    for (const size of [1_000, 10_000, 100_000]) {
      let seed = 100;
      const scores = Array.from({ length: size }, () => {
        seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
        return seed % 100 + 1;
      });
      const { selectionMs, mergeMs, verified } = compareSorts(scores);
      if (!verified) throw new Error('Sort output could not be verified.');
      self.postMessage({ size, selectionMs, mergeMs });
    }
    self.postMessage({ done: true });
  } catch (error) {
    self.postMessage({ error: error.message });
  }
};
