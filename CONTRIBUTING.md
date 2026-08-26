# Contributing

Thanks for your interest in contributing!

## Development Setup

```bash
git clone https://github.com/FarhanDEV2010/url-shortener.git
cd url-shortener
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Running Tests

```bash
pytest -v
```

Please make sure all tests pass before opening a pull request.

## Guidelines

- Keep changes focused — one feature or fix per pull request.
- Follow the existing code style (no comments unless necessary).
- Update the README if you add or change an endpoint.
- Reference related issues in your PR description (`Fixes #123`).

## Reporting Bugs

Open an issue with a clear title, steps to reproduce, and expected vs actual behavior.

## License

By contributing, you agree that your contributions will be licensed under the MIT license.
