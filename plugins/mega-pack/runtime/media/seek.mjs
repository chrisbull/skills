import {stage, localFile} from './local.mjs';
import {pathToFileURL} from 'node:url';
import {loadChromium, pageOptions} from './browser.mjs';

// Optional checks operate on the saved screenshot pixels, not author CSS or an
// uncomposited Canvas buffer. Coordinates are integer pixels from the top left.
function parseProbe(option) {
  const contrast = /^--contrast=(\d+),(\d+):(\d+),(\d+):(\d+(?:\.\d+)?)$/.exec(option);
  const match = contrast || /^--chroma=(\d+),(\d+):(\d+(?:\.\d+)?)$/.exec(option);
  if (match) {
    const [x,y,u,v] = match.slice(1).map(Number), minimum = Number(match.at(-1));
    const points = contrast ? [[x,y],[u,v]] : [[x,y]];
    if (points.flat().every(Number.isSafeInteger) && (contrast
      ? (x !== u || y !== v) && minimum >= 1 && minimum <= 21
      : minimum > 0 && minimum <= 1)) {
      return {kind:contrast ? 'contrast' : 'chroma', points, minimum};
    }
  }
  throw new Error('Invalid color probe. Use --contrast=X,Y:U,V:4.5 or --chroma=X,Y:0.09.');
}

function measure({kind, points, minimum}, pixels) {
  const colors = pixels.map(rgb => '#' + Buffer.from(rgb).toString('hex'));
  const linear = pixels.map(rgb => rgb.map(c => {
    const v = c / 255;
    return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
  }));
  let value;
  if (kind === 'contrast') {
    const [a,b] = linear.map(([r,g,b]) => .2126*r + .7152*g + .0722*b);
    value = (Math.max(a,b) + .05) / (Math.min(a,b) + .05);
  } else {
    // OKLab chroma, not saturation in encoded RGB.
    const [r,g,b] = linear[0];
    const l = Math.cbrt(.4122214708*r + .5363325363*g + .0514459929*b);
    const m = Math.cbrt(.2119034982*r + .6806995451*g + .1073969566*b);
    const s = Math.cbrt(.0883024619*r + .2817188376*g + .6299787005*b);
    value = Math.hypot(1.9779984951*l - 2.428592205*m + .4505937099*s,
                       .0259040371*l + .7827717662*m - .808675766*s);
  }
  return {kind, points, colors, minimum, value, pass:value >= minimum};
}

async function sample(reader, png, probes) {
  // Decode separately so that page scripts can't substitute a different pixel buffer.
  const pixels = await reader.evaluate(async ({data, probes}) => {
    const bytes = Uint8Array.from(atob(data), c => c.charCodeAt(0));
    const image = await createImageBitmap(new Blob([bytes], {type:'image/png'}));
    const canvas = document.createElement('canvas');
    canvas.width = image.width; canvas.height = image.height;
    const ctx = canvas.getContext('2d', {willReadFrequently:true, colorSpace:'srgb'});
    ctx.drawImage(image, 0, 0); image.close();
    return probes.map(({points}) => points.map(([x,y]) => {
      if (x >= canvas.width || y >= canvas.height) throw Error('Color probe outside screenshot');
      return Array.from(ctx.getImageData(x,y,1,1).data).slice(0,3);
    }));
  }, {data:png.toString('base64'), probes});
  return probes.map((probe,i) => measure(probe, pixels[i]));
}

const [html, ...args] = process.argv.slice(2);
const times = args.filter(arg => !arg.startsWith('--'));
const probes = args.filter(arg => arg.startsWith('--')).map(parseProbe);
if (!html || !localFile(html) || !times.length ||
    times.some(t => !/^\d+(?:\.\d+)?$/.test(t) || !Number.isFinite(Number(t)))) {
  throw new Error('Supply a local file and nonnegative times in seconds.');
}
const chromium = await loadChromium();
const batch = stage(times.map(t => `frame-${t}.png`));
const browser = await chromium.launch({channel: 'chrome'}).catch(() => chromium.launch());
try {
  const page = await browser.newPage(pageOptions);
  const reader = probes.length ? await browser.newPage(pageOptions) : null;
  let failed = false;
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('requestfailed', r => errors.push(`Failed resource: ${r.resourceType()}`));
  for (const t of times) {
    const url = pathToFileURL(html);
    url.searchParams.set('t', t);
    await page.goto(url.href);
    if (errors.length) throw new Error(errors.join('; '));
    await page.waitForFunction(() => window.__ready === true, null, {timeout: 10000});
    await page.evaluate(() => document.fonts.ready.then(() => true));
    if (errors.length) throw new Error(errors.join('; '));
    const png = await page.screenshot({path: batch.file(`frame-${t}.png`)});
    if (reader) {
      const checks = await sample(reader, png, probes);
      console.log(JSON.stringify({seconds:Number(t), checks}));
      if (checks.some(check => !check.pass)) failed = true;
    }
  }
  if (failed) throw new Error('Color probe below minimum. No frames published.');
  batch.publish();
} finally {
  await browser.close();
}
