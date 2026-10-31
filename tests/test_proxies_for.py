from lme.pipeline import proxies_for


def test_standin_labels_by_backend() -> None:
    assert "dense=hash256" in proxies_for({"context": "F-RETRIEVE", "store": "C-HYBRID"})
    assert proxies_for({"context": "F-RETRIEVE", "store": "C-HYBRID", "dense_backend": "fastembed"}) == []
    assert "rerank=overlap" in proxies_for(
        {"context": "F-RETRIEVE", "store": "C-HYBRID", "rank": "E-RERANK", "dense_backend": "fastembed"}
    )
    assert proxies_for(
        {
            "context": "F-RETRIEVE",
            "store": "C-HYBRID",
            "rank": "E-RERANK",
            "dense_backend": "fastembed",
            "rerank_backend": "crossencoder",
        }
    ) == []
    assert "graph=no-walk" in proxies_for({"context": "F-RETRIEVE", "store": "C-GRAPH"})
    assert proxies_for({"context": "F-RETRIEVE", "store": "C-GRAPH", "graph_walk": True}) == []


def test_oracle_context_no_proxy() -> None:
    assert proxies_for({"context": "F-ORACLE", "store": "C-DENSE"}) == []
