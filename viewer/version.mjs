// Shared by the build, the offline viewer and the Pages archive.
export function isReleaseTag(tag) {
  return typeof tag === 'string' && /^v(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}$/.test(tag);
}

export function compareTags(a, b) {
  if (!isReleaseTag(a) || !isReleaseTag(b)) throw new Error('Expected release tags like v0.1.0');
  const left = a.slice(1).split('.').map(BigInt);
  const right = b.slice(1).split('.').map(BigInt);
  for (let i = 0; i < 3; i++) {
    if (left[i] !== right[i]) return left[i] > right[i] ? 1 : -1;
  }
  return 0;
}
