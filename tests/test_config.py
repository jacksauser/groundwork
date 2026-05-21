from groundwork.config import csv_list, csv_set, read_toml


def test_csv_list_trims_and_drops_empties():
    assert csv_list("a, b ,,c,") == ["a", "b", "c"]


def test_csv_set_dedupes():
    assert csv_set("a,a,b") == {"a", "b"}


def test_read_toml_missing_returns_empty(tmp_path):
    assert read_toml(tmp_path / "nope.toml") == {}


def test_read_toml_parses(tmp_path):
    p = tmp_path / "c.toml"
    p.write_text('model = "x"\n')
    assert read_toml(p) == {"model": "x"}
