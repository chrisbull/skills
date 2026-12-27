// These helpers execute a project's own HTML, never arbitrary downloads.
// Offline mode prevents accidental network loads; it is not a code sandbox.
export const pageOptions = {offline: true, serviceWorkers: 'block'};

export async function loadChromium() {
  if (process.env.MEGAPACK_TRUST_PAGE !== '1') {
    throw new Error('Inspect the page and its scripts first. Only for trusted local code, set MEGAPACK_TRUST_PAGE=1 on this command.');
  }
  for (const name of ['playwright-core', 'playwright']) {
    try {
      return (await import(name)).chromium;
    } catch (error) {
      if (error.code !== 'ERR_MODULE_NOT_FOUND') throw error;
    }
  }
  throw new Error('No local Playwright. Use a trusted project with playwright-core or playwright installed above the media kit.');
}
