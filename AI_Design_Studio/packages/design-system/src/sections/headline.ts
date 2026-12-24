/** The smallest listed number that is not below `value`, or the largest one listed. */
const upTo = (value: number, steps: readonly number[]) =>
  steps.find((step) => value <= step) ?? steps[steps.length - 1]!;

/** Classes that tell styles.css how long a headline is. Only bold clients' headlines use them. */
export function headlineLength(text: string): string {
  const longest = Math.max(...text.split(/\s+|(?<=-)/).map((word) => word.length));
  const length =
    text.length <= 14
      ? "short"
      : text.length <= 30
        ? "medium"
        : text.length <= 55
          ? "long"
          : "longest";
  return `word-${upTo(longest, [6, 9, 12, 16, 24])} length-${length}`;
}
