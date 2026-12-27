// Optional dependency-cruiser template for flat packages/* workspaces.
// Only files directly under each package root are public entry points.
const root = '^packages/';
const production = `${root}([^/]+)/(?!tests/)`;
const testing = `${root}([^/]+)/tests/`;
const internals = `${root}[^/]+/[^/]+/`;
const ban = (name, from, to) => ({ name, severity: 'error', from, to });

module.exports = {
  forbidden: [
    ban('public-api-for-apps', { pathNot: root }, { path: internals }),
    ban('private-to-owner', { path: production }, { path: internals, pathNot: `${root}$1/` }),
    ban('tests-use-public-api', { path: testing }, { path: internals, pathNot: `${root}$1/tests/` }),
    ban('no-production-fixtures', { path: production }, { path: testing }),
    ban('acyclic-packages', { path: root }, { circular: true }),
  ],
  options: { doNotFollow: { path: '(^|/)node_modules/' } },
};
