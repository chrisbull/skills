// No imports or auto-start. A replay uses the same seed, dimensions and elapsed seconds.
function source(seed, count) {
  if (!Number.isSafeInteger(seed) || !Number.isInteger(count) || count < 1 || count > 1_000_000) {
    throw new RangeError('Expected an integer seed and 1–1,000,000 particles');
  }
  let word = seed >>> 0;
  return () => {
    word = (Math.imul(word, 1664525) + 1013904223) >>> 0;
    return word / 4294967296;
  };
}

function checkTime(seconds) {
  if (!Number.isFinite(seconds) || seconds < 0) throw new RangeError('Expected non-negative seconds');
}

/** Use a dedicated, CSS-sized canvas over the button, with pointer-events:none. */
export function wireBurst(button, canvas, {seed = 1, count = 128} = {}) {
  const random = source(seed, count);
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('Canvas 2D unavailable');
  const host = canvas.ownerDocument.defaultView;
  const media = host.matchMedia?.('(prefers-reduced-motion: reduce)');
  const colours = ['#ffd234', '#ff537b', '#36e2b0', '#7a76ff', '#46c6ff'];
  const pieces = Array.from({length: count}, () => {
    const angle = (random() - 0.5) * 2.3;
    const speed = 250 + 390 * random();
    return {
      vx: Math.sin(angle) * speed, vy: -Math.cos(angle) * speed,
      turn: random() * 6.28, spin: 24 * (random() - 0.5),
      width: 7 + 6 * random(), life: 1.1 + 1.1 * random(),
      colour: colours[Math.floor(random() * colours.length)],
    };
  });
  let pending, disposed = false;

  function clear() { ctx.clearRect(0, 0, canvas.width, canvas.height); }
  function stop() {
    if (pending != null) host.cancelAnimationFrame(pending);
    pending = undefined;
    clear();
  }
  function draw(t) {
    clear();
    const area = canvas.getBoundingClientRect(), origin = button.getBoundingClientRect();
    if (!area.width || !area.height || t >= 2.2) return false;
    const x = origin.left + origin.width / 2 - area.left;
    const y = origin.top + origin.height / 2 - area.top;
    // Solve v' = gravity - drag*v analytically: no dependence on RAF cadence.
    const drag = 1.2, travel = -Math.expm1(-drag * t) / drag;
    const fall = (950 / drag) * (t - travel);
    let alive = false;
    ctx.save();
    ctx.setTransform(canvas.width / area.width, 0, 0, canvas.height / area.height, 0, 0);
    for (const p of pieces) {
      if (t >= p.life) continue;
      alive = true;
      ctx.save();
      ctx.translate(x + p.vx * travel, y + p.vy * travel + fall);
      ctx.rotate(p.turn + p.spin * t);
      ctx.globalAlpha = Math.min(1, (p.life - t) * 3);
      ctx.fillStyle = p.colour;
      ctx.fillRect(-p.width / 2, -1.5, p.width, 3);
      ctx.restore();
    }
    ctx.restore();
    return alive;
  }
  function play() {
    if (disposed || media?.matches) return;
    stop();
    let start;
    function frame(ms) {
      pending = undefined;
      start ??= ms;
      if (!disposed && !media?.matches && draw((ms - start) / 1000)) {
        pending = host.requestAnimationFrame(frame);
      }
    }
    pending = host.requestAnimationFrame(frame);
  }
  function seek(seconds) {
    checkTime(seconds);
    if (disposed) return;
    stop();
    if (!media?.matches) draw(seconds);
  }
  function dispose() {
    if (disposed) return;
    disposed = true;
    stop();
    button.removeEventListener('click', play);
    media?.removeEventListener('change', stop);
  }
  button.addEventListener('click', play);
  media?.addEventListener('change', stop);
  return {play, seek, dispose};
}

/** One Points cloud. Use a host-owned orthographic camera spanning ±1 in x/y at z=2. */
export function createSnow(THREE, scene, {seed = 1, count = 50000, glow = false} = {}) {
  const random = source(seed, count);
  const positions = new Float32Array(count * 3);
  for (let i = 0; i < positions.length; i += 3) {
    positions[i] = 2 * random() - 1; // x
    positions[i + 1] = random();   // start phase
    positions[i + 2] = random();   // relative depth, controls speed and size
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  const clock = {value: 0};
  const material = new THREE.ShaderMaterial({
    uniforms: {u_time: clock}, transparent: true, depthWrite: false, toneMapped: false,
    blending: glow ? THREE.AdditiveBlending : THREE.NormalBlending,
    vertexShader: `
      uniform float u_time;
      varying float fade;
      void main() {
        float age = fract(position.y + u_time * mix(0.04, 0.19, position.z));
        float x = position.x + 0.035 * sin(1.6 * u_time + 6.283185 * position.y);
        float y = 1.0 - 2.0 * age;
        fade = smoothstep(0.0, 0.06, age) * (1.0 - smoothstep(0.94, 1.0, age));
        gl_PointSize = mix(1.5, 4.5, position.z);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(x, y, position.z, 1.0);
      }`,
    fragmentShader: `
      varying float fade;
      void main() {
        float radius = length(gl_PointCoord - vec2(0.5));
        float alpha = 0.82 * fade * (1.0 - smoothstep(0.20, 0.50, radius));
        gl_FragColor = vec4(0.70, 0.84, 1.0, alpha);
        #include <colorspace_fragment>
      }`,
  });
  const points = new THREE.Points(geometry, material);
  points.frustumCulled = false; // the phase attribute is not the rendered Y coordinate
  scene.add(points);
  let disposed = false;
  return {
    points,
    seek(seconds) { checkTime(seconds); if (!disposed) clock.value = seconds; },
    dispose() {
      if (disposed) return;
      disposed = true;
      scene.remove(points);
      geometry.dispose();
      material.dispose();
    },
  };
}
