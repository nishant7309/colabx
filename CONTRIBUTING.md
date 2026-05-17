# Contributing

This project touches a fragile browser automation surface, so small focused
changes are preferred.

Before opening a pull request:

```bash
pip install -e ".[dev]"
pytest
ruff check .
```

Please keep the safety model intact:

- no hosted Google credential storage
- no account sharing features
- no SSH or remote desktop mode
- no claims that consumer Colab GPUs are guaranteed
