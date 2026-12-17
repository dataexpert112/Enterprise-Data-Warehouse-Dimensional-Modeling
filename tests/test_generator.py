import tempfile
from pathlib import Path

from src.generator.generate_source_data import generate


def test_generate_source_data_is_deterministic():
    with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
        counts_a = generate(Path(first), customer_count=20, order_count=100, seed=42)
        counts_b = generate(Path(second), customer_count=20, order_count=100, seed=42)
        assert counts_a == counts_b
        assert counts_a["customers"] == 20
        assert counts_a["orders"] == 100
        assert (Path(first) / "orders.csv").read_bytes() == (Path(second) / "orders.csv").read_bytes()
        assert len(list(Path(first).glob("*.csv"))) == 10
