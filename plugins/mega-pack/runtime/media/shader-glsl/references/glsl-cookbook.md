<!-- Changed from iart-ai/webgl-animation-skills@e4430a8 (MIT) -->

# GLSL Cookbook

Choose the functions needed by your fragment shader, including their dependencies. Use your own textures in place of the sample filenames. The wiring assumes a local Three.js build, camera, scene and renderer. For WebGL 1, enable standard derivatives before using `fwidth`.

## Cosine palettes (Inigo Quilez)

`color = a + b * cos(2π * (c * t + d))`. Tune the four vec3s.
```glsl
vec3 palette(float t, vec3 a, vec3 b, vec3 c, vec3 d){
  return a + b * cos(6.28318 * (c * t + d));
}
// Pleasant default (rainbow-ish):
// a = vec3(0.5), b = vec3(0.5), c = vec3(1.0), d = vec3(0.0, 0.33, 0.67)
// Warm sunset: a=vec3(0.5,0.5,0.5) b=vec3(0.5,0.5,0.5) c=vec3(1.0,1.0,0.5) d=vec3(0.8,0.9,0.3)
```
Drive `t` with `length(p) + u_time * 0.2` for radial pulses, or `fbm(p)` for organic color fields.

## Hash and value noise

```glsl
float hash21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123); }
vec2  hash22(vec2 p){
  p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)));
  return fract(sin(p) * 43758.5453);
}

float valueNoise(vec2 p){
  vec2 i = floor(p), f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}
```

## Gradient (Perlin-style) noise

```glsl
float gradNoise(vec2 p){
  vec2 i = floor(p), f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  float a = dot(hash22(i)               * 2.0 - 1.0, f);
  float b = dot(hash22(i + vec2(1,0))   * 2.0 - 1.0, f - vec2(1,0));
  float c = dot(hash22(i + vec2(0,1))   * 2.0 - 1.0, f - vec2(0,1));
  float d = dot(hash22(i + vec2(1,1))   * 2.0 - 1.0, f - vec2(1,1));
  return mix(mix(a, b, u.x), mix(c, d, u.x), u.y) * 0.5 + 0.5;
}
```

## Simplex noise 2D

This version uses `hash21` above for a gradient angle at each triangle vertex. Use high precision in the fragment shader.

```glsl
float cornerWeight(vec2 vertex, vec2 delta) {
  float angle = 6.28318530718 * hash21(vertex);
  float weight = max(0.5 - dot(delta, delta), 0.0);
  weight *= weight;
  return weight * weight * dot(delta, vec2(cos(angle), sin(angle)));
}
float snoise(vec2 p) {
  const float skew = 0.36602540378, unskew = 0.21132486541;
  vec2 cell = floor(p + vec2((p.x + p.y) * skew));
  vec2 local = p - cell + vec2((cell.x + cell.y) * unskew);
  vec2 side = local.x > local.y ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
  float center = cornerWeight(cell, local);
  float adjacent = cornerWeight(cell + side, local - side + vec2(unskew));
  float opposite = cornerWeight(cell + vec2(1.0), local - vec2(1.0 - 2.0 * unskew));
  return 64.0 * (center + adjacent + opposite);
}
```

## fbm (fractal Brownian motion)

```glsl
float fbm(vec2 p){
  float v = 0.0, a = 0.5;
  mat2 rot = mat2(0.8, 0.6, -0.6, 0.8);              // rotate each octave to hide grid
  for (int i = 0; i < 6; i++){
    v += a * snoise(p);
    p = rot * p * 2.0;
    a *= 0.5;
  }
  return v;
}
```

## Domain warping (fluid / marble)

```glsl
float warped(vec2 p, float t){
  vec2 q = vec2(fbm(p + vec2(0.0, 0.0)),
                fbm(p + vec2(5.2, 1.3)));
  vec2 r = vec2(fbm(p + 4.0 * q + vec2(1.7, 9.2) + 0.15 * t),
                fbm(p + 4.0 * q + vec2(8.3, 2.8) + 0.12 * t));
  return fbm(p + 4.0 * r);
}
```
Use the result both as a luminance/height field and to drive a palette: `vec3 col = palette(warped(p,t), ...);`.

## SDF shape library

Closed shapes return signed distance (negative inside). The line segment returns unsigned distance to its centreline: subtract a positive stroke radius before using the fill mask. `opSubtract(a,b)` below removes B from A. Render with the AA mask below.
```glsl
float sdCircle(vec2 p, float r){ return length(p) - r; }
float sdBox(vec2 p, vec2 b){ vec2 d = abs(p) - b; return length(max(d, 0.0)) + min(max(d.x, d.y), 0.0); }
float sdRoundBox(vec2 p, vec2 b, float r){ return sdBox(p, b - r) - r; }
float sdSegment(vec2 p, vec2 a, vec2 b){
  vec2 pa = p - a, ba = b - a;
  float span = dot(ba, ba);
  if (span == 0.0) return length(pa);
  float h = clamp(dot(pa, ba) / span, 0.0, 1.0);
  return length(pa - ba * h);
}
float sdHexagon(vec2 p, float r){
  const vec3 k = vec3(-0.866025404, 0.5, 0.577350269);
  p = abs(p);
  p -= 2.0 * min(dot(k.xy, p), 0.0) * k.xy;
  p -= vec2(clamp(p.x, -k.z * r, k.z * r), r);
  return length(p) * sign(p.y);
}
// Boolean ops:
float opUnion(float a, float b){ return min(a, b); }
float opSubtract(float a, float b){ return max(a, -b); }
float opIntersect(float a, float b){ return max(a, b); }
float opSmoothUnion(float a, float b, float k){
  if (k <= 0.0) return min(a, b);
  float h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0);
  return mix(b, a, h) - k * h * (1.0 - h);
}
// Antialiased fill from a distance d:
float fill(float d){ float w = max(fwidth(d), 0.00001); return 1.0 - smoothstep(-w, w, d); }
```

## Image transition shaders (complete)

Supply `uniform sampler2D u_from, u_to; uniform float u_progress; varying vec2 vUv;` once and choose one main function. Keep progress in [0,1]. Include `hash21` and `valueNoise` above for the dissolve; the glitch needs `hash21`. For direct Three.js display add the colour conversion described in the wiring below to the selected `main`. Use linear intermediate results if converting in a later pass.

### Dissolve / noise wipe
```glsl
void main(){
  float n = valueNoise(vUv * 18.0);
  float edge = mix(-0.08, 1.08, u_progress);
  float t = smoothstep(edge - 0.08, edge + 0.08, n);
  gl_FragColor = mix(texture2D(u_to, vUv), texture2D(u_from, vUv), t);
}
```

### Displacement transition
```glsl
uniform sampler2D u_disp;
void main(){
  float d = texture2D(u_disp, vUv).r;
  vec2 uvFrom = vUv + vec2(d * u_progress * 0.4, 0.0);
  vec2 uvTo   = vUv - vec2(d * (1.0 - u_progress) * 0.4, 0.0);
  gl_FragColor = mix(texture2D(u_from, uvFrom),
                     texture2D(u_to,   uvTo), u_progress);
}
```

### Glitch + chromatic aberration

```glsl
uniform float u_time;
vec4 splitRGB(sampler2D imageMap, vec2 uv, float offset) {
  vec2 delta = vec2(offset,0.0);
  vec4 center = texture2D(imageMap,uv);
  return vec4(texture2D(imageMap,uv+delta).r, center.g,
              texture2D(imageMap,uv-delta).b, center.a);
}
void main() {
  float p = clamp(u_progress,0.0,1.0);
  float weight = 4.0*p*(1.0-p);
  float stripe = hash21(vec2(floor(vUv.y*30.0),floor(u_time*12.0)));
  float jump = (stripe-.5)*step(.7,stripe)*weight*.16;
  vec2 uv = vUv + vec2(jump,0.0);
  gl_FragColor = mix(splitRGB(u_from,uv,weight*.005), splitRGB(u_to,uv,weight*.005), p);
}
```

The shift and channel separation both vanish at progress 0 and 1. Check the two stills against unmodified A and B. Snapshot with `u_time` held fixed so row randomness doesn't contaminate comparisons.

## Three.js wiring with textures

Create the material first, but do **not** draw it until the sampler uniforms are populated below. The baseline writes linear colours for an output pass. For direct display with a compatible Three.js build, insert `#include <colorspace_fragment>` on its own line at the end of `main`, before its closing brace. Raw GLSL outside Three.js cannot resolve Three's includes.

```js
import * as THREE from 'three';
const uniforms = {
  u_from: {value:null}, u_to: {value:null}, u_disp: {value:null},
  u_progress: {value:0}, u_time: {value:0}
};
// VERT passes UV:
const VERT = `
  varying vec2 vUv;
  void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }
`;
// Self-contained baseline. Replace this body with a transition and its helpers.
const FRAG = `
  varying vec2 vUv;
  uniform sampler2D u_from, u_to;
  uniform float u_progress;
  void main(){
    gl_FragColor = mix(texture2D(u_from, vUv), texture2D(u_to, vUv), clamp(u_progress, 0.0, 1.0));
  }
`;
const mat = new THREE.ShaderMaterial({ uniforms, vertexShader: VERT, fragmentShader: FRAG });
```

Use this loader for three new, privately owned textures, not a shared application cache. Wait for all results, even after an error, so successful loads can be released. The first two files are colour images authored in sRGB. A displacement map is **data**; don't apply sRGB conversion to it.

```js
async function loadMaps(loader, paths, colorSpace) {
  const results = await Promise.allSettled(paths.map(async path => loader.loadAsync(path)));
  const failure = results.find(result => result.status === 'rejected');
  if (failure) {
    for (const result of results) {
      if (result.status === 'fulfilled') result.value.dispose();
    }
    throw failure.reason;
  }
  const [from, to, displacement] = results.map(result => result.value);
  from.colorSpace = to.colorSpace = colorSpace;
  return [from, to, displacement];
}
```

```js
const [from, to, displacement] = await loadMaps(new THREE.TextureLoader(),
  ['a.jpg','b.jpg','disp.png'], THREE.SRGBColorSpace);
uniforms.u_from.value = from;
uniforms.u_to.value = to;
uniforms.u_disp.value = displacement;
// Now render; for a timed transition animate uniforms.u_progress.value from 0 to 1.
```

Use this material on a visible UV-mapped mesh in the current scene. Set the renderer output colour space to match the destination. Use `colorspace_fragment` for direct display with a compatible Three.js version, or omit it if the output pass handles conversion. For a WebGL 1 target, non-power-of-two images need clamp-to-edge wrapping on both axes and a non-mipmapped minification filter (e.g. `THREE.LinearFilter` and `generateMipmaps = false`). WebGL 2 removes this particular size restriction. Check loads, bindings, UVs and draw state before attributing black pixels to texture dimensions. On teardown dispose the three owned textures and material independently.

## GLSL ES 3.00 migration (WebGL2)

Add `#version 300 es` as the **first line**, then:
- `attribute` → `in` (vertex), `varying` → `out`/`in`, `texture2D` → `texture`.
- Declare `out vec4 fragColor;` and write to it instead of `gl_FragColor`.
- Gains: `texelFetch`, `textureLod`, integer types, `flat` qualifiers, dynamic-length-safe loops still need constant bounds for unrolling on some drivers.
For Three.js ShaderMaterial set `glslVersion: THREE.GLSL3` and omit a manual version line. Three.js supplies that directive.

## Inspect a clock-driven field, one frame at a time

First run the solid, discard and broken-program controls in `webmotion:shader-glsl`. For a procedural field that needs **both** `uniform float u_time` and `uniform vec2 u_resolution`, use `checkProgram` from that procedure and the function below. Use a fresh, dedicated canvas with explicit CSS dimensions and no border, not a renderer's canvas. This deliberately recompiles for each inspection, not for playback. It requires a complete WebGL 2 fragment source; no textures, shader chunks or implicit uniforms.

```js
function inspectField(canvas, fragment, seconds = 0) {
  if (!Number.isFinite(seconds) || seconds < 0) throw new RangeError('time');
  const host = canvas.ownerDocument.defaultView;
  const dpr = Math.min(host.devicePixelRatio, 2);
  const w = Math.round(canvas.clientWidth*dpr), h = Math.round(canvas.clientHeight*dpr);
  if (!w || !h || w > 8192 || h > 8192 || w*h > 16777216) throw new RangeError('field dimensions');
  canvas.width = w; canvas.height = h;
  const gl = canvas.getContext('webgl2', {antialias:false});
  if (!gl || gl.isContextLost()) throw new Error('WebGL 2 unavailable or lost');
  const width = gl.drawingBufferWidth, height = gl.drawingBufferHeight;
  if (!width || !height) throw new Error('empty drawing buffer');
  const time = host.matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : seconds;
  const vs = gl.createShader(gl.VERTEX_SHADER), fs = gl.createShader(gl.FRAGMENT_SHADER);
  const program = gl.createProgram();
  try {
    if (!vs || !fs || !program) throw new Error('WebGL allocation failed');
    gl.shaderSource(vs, `#version 300 es
      void main() {
        float x = (gl_VertexID & 1) == 0 ? -1.0 : 1.0;
        gl_Position = vec4(x, gl_VertexID < 2 ? -1.0 : 1.0, 0.0, 1.0);
      }`);
    gl.shaderSource(fs, fragment);
    for (const shader of [vs, fs]) { gl.compileShader(shader); gl.attachShader(program, shader); }
    gl.linkProgram(program);
    checkProgram(gl, vs, fs, program);
    const location = name => {
      const slot = gl.getUniformLocation(program, name);
      if (slot === null) throw new Error(`Linked but ${name} is missing or inactive`);
      return slot;
    };
    gl.useProgram(program);
    gl.uniform2f(location('u_resolution'), width, height);
    gl.uniform1f(location('u_time'), time);
    gl.viewport(0, 0, width, height);
    gl.clearColor(0,0,0,0); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    const pixel = new Uint8Array(4);
    gl.readPixels(Math.floor(width/2), Math.floor(height/2), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
    if (gl.isContextLost() || gl.getError() !== gl.NO_ERROR) throw new Error('Check uniform types and draw state');
    return {width, height, time, pixel:[...pixel]};
  } finally {
    gl.useProgram(null); gl.deleteProgram(program); gl.deleteShader(vs); gl.deleteShader(fs);
  }
}
```

To isolate the aurora math in the full-screen example, keep the contents of `fragmentShader`, add the version line above followed by `precision highp float; out vec4 color;`, replace `gl_FragColor` with `color` and omit the renderer's `colorspace_fragment` include. Compare `inspectField(canvas, source, 0)` with `inspectField(canvas, source, 1)`. The ridge leaves the centre; under reduced motion both draws pin time to zero. The reported bytes are **before** display conversion. A matching centre alone does not mean a static frame. Check other pixels and the rendered page; this does not test Three.js or composited overlays.

## Mobile precision gotchas

- `mediump float` has ~10-bit mantissa; large UV coordinates (e.g. `uv * 1000.0`) lose precision and produce visible stepping. Use `highp` for noise domains or keep coordinates small.
- `fwidth` requires the `OES_standard_derivatives` extension in WebGL1 — get it from the GL context and enable with `#extension GL_OES_standard_derivatives : enable`. Always available in WebGL2.
- Render heavy fbm/domain-warp shaders to a half-resolution `WebGLRenderTarget` and upscale; compare edge quality and set the resolution uniform to the actual target dimensions.

---
Build from noise, palettes, and SDFs and a fragment shader paints anything.
