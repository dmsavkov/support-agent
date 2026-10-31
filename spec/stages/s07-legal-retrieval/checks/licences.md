# Licences — s07 data

No dataset file is committed or redistributed. The mirrors stay under gitignored `data/legal/`.

| Part | What this tree uses | Licence as recorded |
|---|---|---|
| LegalBench-RAG questions and spans | `awinml/legalbench-rag` | MIT (Pipitone and Houir Alami, 2024) |
| PrivacyQA | that mirror | MIT |
| ContractNLI | that mirror | CC BY 4.0 |
| CUAD v1 | that mirror | CC BY 4.0 |
| MAUD | that mirror | Not stated in the MAUD repository; not verified |
| Russian copy | `thethomasmore/legalbench-rag-bilingual_v1_public` | Card says Apache-2.0 and calls CUAD and ContractNLI "MIT". Upstream of those two is CC BY 4.0. The card says translations were produced with GPT-4o. The record field `annotator` is `translation-haiku-v1` (3,737) and `translation-claude-code-v1` (1,281). |

The Russian copy is a pipeline and morphology check, not a quality benchmark. SHA256 of the English tree is verified from the mirror's `SHA256SUMS` at prep time.
