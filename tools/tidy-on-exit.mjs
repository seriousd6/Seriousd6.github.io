// Remove a test browser's folder however the script ends: finished, failed or crashed. Each folder is 30 to 100 MB in the
// computer's temp folder, and 750 of them left behind filled the disk (2026-12-26). Any script that starts a browser with
// its own --user-data-dir calls this right after making the folder:  tidyOnExit(() => ({ chrome, profile }));
// A script killed outright cannot tidy, so do not count on this for a run stopped from Task Manager.
import fs from 'node:fs';

const wait = (ms) => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);

export function tidyOnExit(current) {
  process.on('exit', () => {
    const { chrome, profile } = current();
    if (!profile || !fs.existsSync(profile)) return;
    try { chrome?.kill(); } catch { /* already gone */ }
    // Chrome goes on writing for a moment after it is told to stop: try again until the folder stays gone.
    for (let i = 0; i < 40; i++) {
      try { fs.rmSync(profile, { recursive: true, force: true }); } catch { /* still in use */ }
      wait(250);
      if (!fs.existsSync(profile)) return;
    }
    console.log('The test browser\'s folder could not be removed: ' + profile);
  });
  for (const signal of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(signal, () => process.exit(1));
}
