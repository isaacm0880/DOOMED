// A two-second recording holds tick then tock, each impact 120 ms into its beat.
export const TICK_IMPACT = 0.12;
export const ROLL_SECONDS = 0.24;
export function tickStarts(duration, position, rolling, stopAt=Infinity) {
  const shift = rolling ? 0 : -TICK_IMPACT;
  const starts = [];
  for (let second = 1; second <= Math.min(Math.ceil(duration), Math.floor(stopAt)); second++) {
    const start = second + shift;
    if (start + 1 <= position) continue;
    starts.push({ phase: (second-1)%2, at: Math.max(0, start - position), offset: Math.max(0, position - start), remaining: duration - Math.max(start, position) });
  }
  return starts.filter(tick => tick.remaining > 0);
}
