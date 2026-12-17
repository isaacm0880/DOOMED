// The recorded tick's impact is 120 ms into its one-second sample.
export const TICK_IMPACT = 0.12;
export const ROLL_SECONDS = 0.24;
export function tickStarts(duration, position, rolling) {
  const shift = rolling ? 0 : -TICK_IMPACT;
  const starts = [];
  for (let second = 1; second <= Math.ceil(duration); second++) {
    const start = second + shift;
    if (start + 1 <= position) continue;
    starts.push({ at: Math.max(0, start - position), offset: Math.max(0, position - start), remaining: duration - Math.max(start, position) });
  }
  return starts.filter(tick => tick.remaining > 0);
}
