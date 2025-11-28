/**
 * Format seconds as HH:MM:SS or MM:SS
 *
 * Returns MM:SS for times < 1 hour
 * Returns HH:MM:SS for times >= 1 hour
 *
 * @param seconds - Time in seconds (numeric)
 * @returns Formatted time string
 *
 * @example
 * formatTime(45) // "00:45"
 * formatTime(970) // "16:10"
 * formatTime(3723) // "01:02:03"
 */
export function formatTime(seconds: number): string {
  // Ensure we have a valid number
  if (typeof seconds !== "number" || isNaN(seconds) || seconds < 0) {
    return "00:00";
  }

  const totalSeconds = Math.floor(seconds);
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const secs = totalSeconds % 60;

  // Format as HH:MM:SS if >= 1 hour, otherwise MM:SS
  if (hours > 0) {
    return `${hours.toString().padStart(2, "0")}:${minutes
      .toString()
      .padStart(2, "0")}:${secs.toString().padStart(2, "0")}`;
  } else {
    return `${minutes.toString().padStart(2, "0")}:${secs
      .toString()
      .padStart(2, "0")}`;
  }
}
