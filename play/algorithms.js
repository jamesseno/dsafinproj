export function linearSearch(records, id) {
  const index = records.findIndex(record => record.record_id === id);
  return { index, comparisons: index < 0 ? records.length : index + 1 };
}

export function binarySearch(records, id) {
  let low = 0;
  let high = records.length - 1;
  let comparisons = 0;
  while (low <= high) {
    const mid = Math.floor((low + high) / 2);
    const current = records[mid].record_id;
    comparisons++;
    if (current === id) return { index: mid, comparisons };
    if (current < id) low = mid + 1;
    else high = mid - 1;
  }
  return { index: -1, comparisons };
}

export function selectionSort(scores) {
  const sorted = scores.slice();
  for (let start = 0; start < sorted.length - 1; start++) {
    let smallest = start;
    for (let index = start + 1; index < sorted.length; index++) {
      if (sorted[index] < sorted[smallest]) smallest = index;
    }
    if (smallest !== start) {
      const previous = sorted[start];
      sorted[start] = sorted[smallest];
      sorted[smallest] = previous;
    }
  }
  return sorted;
}

export function mergeSort(scores) {
  if (scores.length <= 1) return scores.slice();
  const middle = Math.floor(scores.length / 2);
  const left = mergeSort(scores.slice(0, middle));
  const right = mergeSort(scores.slice(middle));
  const merged = [];
  let a = 0;
  let b = 0;
  while (a < left.length && b < right.length) {
    if (left[a] <= right[b]) merged.push(left[a++]);
    else merged.push(right[b++]);
  }
  return merged.concat(left.slice(a), right.slice(b));
}

export function compareSorts(scores) {
  const mergeStart = performance.now();
  const merged = mergeSort(scores);
  const mergeMs = performance.now() - mergeStart;

  const selectionStart = performance.now();
  const selected = selectionSort(scores);
  const selectionMs = performance.now() - selectionStart;
  let verified = merged.length === scores.length && selected.length === scores.length;
  for (let index = 0; verified && index < merged.length; index++) {
    verified = merged[index] === selected[index] && (index === 0 || merged[index - 1] <= merged[index]);
  }
  return { size: scores.length, selectionMs, mergeMs, verified, merged };
}

export class Roster {
  head = null;
  size = 0;

  *[Symbol.iterator]() {
    for (let node = this.head; node; node = node.next) yield node.record;
  }

  insert(record, position = this.size) {
    let previous = null;
    let next = this.head;
    for (let index = 0; index < position; index++) {
      previous = next;
      next = next.next;
    }
    const node = { record, next };
    if (previous) previous.next = node;
    else this.head = node;
    this.size++;
  }

  remove(id) {
    let previous = null;
    let node = this.head;
    let position = 0;
    while (node && node.record.record_id !== id) {
      previous = node;
      node = node.next;
      position++;
    }
    if (!node) return null;
    if (previous) previous.next = node.next;
    else this.head = node.next;
    this.size--;
    return { record: node.record, position };
  }
}
