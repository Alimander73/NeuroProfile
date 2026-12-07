# data/

**EEG recordings never enter this repository.** See
[ADR-0003](../docs/architecture/adr/0003-eeg-data-outside-git.md).

| Path | Versioned | Contents |
|---|---|---|
| `manifests/` | **yes** | One manifest per dataset: identity, licence, file list, `sha256` per file |
| `raw/` | no | Downloaded datasets, exactly as the provider published them |
| `interim/` | no | Intermediate artifacts of a pipeline |
| `processed/` | no | Epochs, feature matrices, anything derived |
| `cache/` | no | Anything recomputable and discardable |

Everything except `manifests/` is in `.gitignore`.

## How a result stays traceable

A result is not reproduced by cloning data. It is reproduced by:

1. Reading the manifest that the result cites.
2. Fetching the files it names from the provider.
3. Verifying every `sha256`.
4. Running the pipeline at the commit the experiment record cites.

A pipeline **refuses to run** on a file whose checksum does not match its manifest. A mismatch is
an error, never a warning: a silent mismatch would make every number downstream unfalsifiable.

## Before a dataset is downloaded

1. Its datasheet exists in [`../docs/science/datasets/`](../docs/science/datasets/), reviewed
   against its publication, labels, acquisition conditions and licence.
2. **The owner has approved it.** Downloading data is a decision, not a routine task, because of
   licence terms and because the selected subset is itself a scientific choice.
3. Its manifest names the subset actually used. Large datasets are never fetched whole.

## No personal data

Only de-identified public datasets. Nothing identifying about any participant enters this
repository or the derived artifacts.
