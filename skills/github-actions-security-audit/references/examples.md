# Examples

## Vector 9: piped installer in a release job

Unsafe. The job runs whatever the host serves at that moment, and it holds a publish token.

```yaml
jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<sha>
      - run: curl -fsSL https://example.com/install.sh | bash
      - run: npm publish
        env:
          NODE_AUTH_TOKEN: ${{ secrets.NPM_TOKEN }}
```

Safer. Download, check a digest recorded in the repository, then run the local copy.

```yaml
      - run: |
          curl -fsSL -o install.sh https://example.com/install.sh
          echo "<known-sha256>  install.sh" | sha256sum -c -
          bash install.sh
```

## Vector 9: mutable fetch and run

Unsafe. `main` is whatever that branch points at when the job runs.

```yaml
- run: git clone --branch main https://github.com/example/tools tools
- run: ./tools/setup.sh
```

Safer. Check out one immutable commit.

```yaml
- run: |
    git clone https://github.com/example/tools tools
    git -C tools checkout <full-40-character-commit>
    ./tools/setup.sh
```

## Vector 10: install scripts beside a publish token

Unsafe. A compromised dependency's `postinstall` runs before any test, with the token in the environment.

```yaml
- run: npm ci
  env:
    NODE_AUTH_TOKEN: ${{ secrets.NPM_TOKEN }}
```

Safer. The privileged job installs without running dependency scripts.

```yaml
- run: npm ci --ignore-scripts
  env:
    NODE_AUTH_TOKEN: ${{ secrets.NPM_TOKEN }}
```

Not this vector: `npm ci` in a test job with `permissions: contents: read` and no secrets. Note it only if the job later gains a secret or a write permission.

## Vector 1: PR title in a shell step

Unsafe:

```yaml
- run: echo "Building PR ${{ github.event.pull_request.title }}"
```

Safer:

```yaml
- env:
    PR_TITLE: ${{ github.event.pull_request.title }}
  run: echo "Building PR $PR_TITLE"
```
