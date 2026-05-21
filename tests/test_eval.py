from groundwork.eval import compute_metrics, load_csv_manifest, run_eval


def _results():
    return [
        {"label": "a", "prediction": "a", "group": "x"},
        {"label": "a", "prediction": "b", "group": "x"},
        {"label": "b", "prediction": "b", "group": "y"},
        {"label": "b", "prediction": None, "error": "boom", "group": "y"},
    ]


def test_compute_metrics_counts_and_accuracy():
    m = compute_metrics(_results(), group_by=["group"])
    assert (m["total"], m["valid"], m["errors"]) == (4, 3, 1)
    assert m["accuracy"] == round(2 / 3, 4)
    assert len(m["misclassifications"]) == 1


def test_compute_metrics_per_class():
    m = compute_metrics(_results())
    assert set(m["per_class"]) == {"a", "b"}
    # label a: tp=1 (a/a), fp=0, fn=1 (a/b)
    assert m["per_class"]["a"]["precision"] == 1.0
    assert m["per_class"]["a"]["recall"] == 0.5


def test_compute_metrics_group_accuracy():
    m = compute_metrics(_results(), group_by=["group"])
    assert m["per_group"]["x"]["accuracy"] == 0.5
    assert m["per_group"]["y"]["accuracy"] == 1.0


def test_run_eval_writes_files_and_handles_errors(tmp_path):
    items = [{"label": "a", "id": 1}, {"label": "b", "id": 2}, {"label": "a", "id": 3}]

    def predict(item):
        if item["id"] == 2:
            raise RuntimeError("boom")
        return {"prediction": "a"}

    metrics = run_eval(items, predict, tmp_path, metadata={"run": "test"})
    assert metrics["run"] == "test"
    assert (metrics["valid"], metrics["errors"]) == (2, 1)
    assert metrics["accuracy"] == 1.0
    names = [p.name for p in tmp_path.iterdir()]
    assert any(n.startswith("results_") for n in names)
    assert any(n.startswith("metrics_") for n in names)


def test_load_csv_manifest(tmp_path):
    p = tmp_path / "m.csv"
    p.write_text("path,label\nx.jpg,a\ny.jpg,b\n", encoding="utf-8")
    assert load_csv_manifest(p) == [
        {"path": "x.jpg", "label": "a"},
        {"path": "y.jpg", "label": "b"},
    ]
