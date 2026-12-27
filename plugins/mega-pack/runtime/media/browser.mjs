// These helpers execute a project's own HTML, never arbitrary downloads.
// Offline mode prevents accidental network loads; it is not a code sandbox.
import {createRequire} from 'node:module';
import {realpathSync, statSync} from 'node:fs';
import {basename, isAbsolute, relative, sep} from 'node:path';
import {pathToFileURL} from 'node:url';

export const pageOptions = {offline: true, serviceWorkers: 'block'};

export async function loadChromium() {
  if (process.env.MEGAPACK_TRUST_PAGE !== '1') {
    throw new Error('Inspect the page and its scripts first. Only for trusted local code, set MEGAPACK_TRUST_PAGE=1 on this command.');
  }
  // An installed plugin needn't have a node_modules tree of its own. Only use an
  // explicit trusted package path, never resolve executable dependencies from a page.
  const pkg = process.env.MEGAPACK_PLAYWRIGHT;
  if (pkg !== undefined) {
    if (!isAbsolute(pkg) || !['playwright-core', 'playwright'].includes(basename(pkg)) ||
        !statSync(pkg, {throwIfNoEntry: false})?.isDirectory()) {
      throw new Error('MEGAPACK_PLAYWRIGHT must name an existing absolute Playwright package directory.');
    }
    const dir = realpathSync(pkg);
    const file = realpathSync(createRequire(import.meta.url).resolve(dir + sep));
    const rel = relative(dir, file);
    if (!rel || rel.startsWith('..' + sep) || rel === '..' || isAbsolute(rel)) throw new Error('Playwright entry is outside its package.');
    const module = await import(pathToFileURL(file).href);
    const chromium = module.chromium ?? module.default?.chromium;
    if (typeof chromium?.launch !== 'function') throw new Error('The selected package cannot launch Chromium.');
    return chromium;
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
