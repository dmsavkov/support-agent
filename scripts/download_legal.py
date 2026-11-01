"""Download the LegalBench-RAG mirrors into gitignored data/legal/."""

from __future__ import annotations

from huggingface_hub import snapshot_download

from legal.paths import EN_ROOT, RU_ROOT


def main() -> None:
    EN_ROOT.mkdir(parents=True, exist_ok=True)
    RU_ROOT.mkdir(parents=True, exist_ok=True)
    snapshot_download("awinml/legalbench-rag", repo_type="dataset", local_dir=str(EN_ROOT))
    snapshot_download(
        "thethomasmore/legalbench-rag-bilingual_v1_public",
        repo_type="dataset",
        local_dir=str(RU_ROOT),
    )
    print(f"en {EN_ROOT}")
    print(f"ru {RU_ROOT}")


if __name__ == "__main__":
    main()
