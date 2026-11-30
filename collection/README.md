# Fixed-block input for the public v11.0 population collector

The v11.0 population classifier and resolver instantiate the same RPC client. The original client requests the current head on each state read; the resolver also resumes from an unversioned cache. The v14 patch binds both population entry points to one numeric block, keeps caches separate by block and input contents, and records the block in the classification and attribution tables. The classification and address nomination rules are the original v11.0 rules. This integration was tested offline. The v12 follow-up used block 25,290,492. These files cannot retrospectively identify a block for the historical v11 observations.

## Offline verification

From the supplementary archive root, with Python 3, pandas, PyYAML and git available:

```sh
python collection/check_fixed_block.py --v11-zip /path/to/replication_artifact_v11_github.zip
```

The archive must contain `src/collect/rpc_client.py`, `src/detect/run_detection.py`, `src/detect/proxy_slots.py`, and `src/resolve/controller_resolver.py` at the release root. The test checks and applies the patch to temporary copies, then runs the actual classifier and resolver entry points on one fictitious record. The HTTP transport and checksum normalization are mocked; CSV substitutes for Parquet in this test. At each of two block numbers, ten synthetic reads cover code, storage and call methods. The test checks every block tag, output provenance, same-block resume and the refusal of mixed or unstamped classifier data, without contacting an endpoint. The three primary slots in the YAML are checked against the release's `config/storage_slots.json`.

## Applying the integration to a v11.0 checkout

Run from a fresh extracted v11.0 code release. Set `supplement_dir` to the absolute path to the extracted Online Resource 1. The bundled YAML supplies the filename read by the original classifier; the public source archive supplied it only as a partial JSON configuration. Its three additional fallback values are the Ethereum Keccak-256 digests of `org.zeppelinos.proxy.implementation`, `org.zeppelinos.proxy.admin`, and `PROXIABLE`, as named in the v11 classifier.

```sh
git apply --check "$supplement_dir/collection/fixed_block_collection.patch"
git apply "$supplement_dir/collection/fixed_block_collection.patch"
test -e config/proxy_slots.yaml || cp "$supplement_dir/collection/proxy_slots.yaml" config/proxy_slots.yaml
```

In a checkout with the v11 runtime dependencies installed (including PyYAML), the existing population commands accept a fixed block through the environment:

```sh
export SNAPSHOT_BLOCK=25290492
python src/detect/run_detection.py --input /path/to/authorized_population.csv
python src/resolve/controller_resolver.py
```

The input CSV contains an `address` column. Historical collection requires an Ethereum archive endpoint that retains state for the selected block, configured with `ETH_RPC_URL`. The two commands above use their block-specific defaults. The second reads the first command's classification table. Both write to `data/snapshots/<hex-block>/processed/`; the associated resume logs are segregated by block and input-content digest. With no block setting, the patch retains the v11 moving-head query and conventional directory layout. For a pinned collection the resolver rejects an explicit input lacking the matching block, before making state reads. Source checksums, cached v11 head records and prior classification paths supply no missing historical block information.
