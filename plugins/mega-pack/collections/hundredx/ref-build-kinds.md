<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Build rules and product kinds

## Build rules and product kinds

Principles 1 to 13 are in section "Fix, feature, principles and the finished product". This section has the last two principles and the other kinds of product.

### Principles 14 and 15

14. **Guard the boundaries.** Validate at the edges, such as input, network and storage, and trust internal types.
15. **Make operations idempotent.** A command run again after a crash converges to the same state. `100x init`, `100x finish` and the watchdog work this way, and build steps should too.

### Other kinds of product

- A game: start, play, lose or win, and start again, with settings and progress saved. Sound can be turned off.
- A command line tool or a library: install, help, errors with a way out, exit codes, and the first example in the README works as written.
- A website: every page has real words, forms arrive somewhere, and shared links show a title and a picture.
