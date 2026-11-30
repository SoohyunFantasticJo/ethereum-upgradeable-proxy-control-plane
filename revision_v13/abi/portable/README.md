# Recompute both ABI-rule checks from the bundled input

From this directory, run:

    python verify.py
    python verify.py --output results.json

Python 3.10 or later is sufficient. Both commands use only the standard library, the included compressed input and the two expected aggregate files in the parent directory. The verifier computes set differences, per-history flags, MIS, CSW, MCE, group totals, tied midranks and Spearman correlation before comparing the results with the independent full-archive outputs. It reports 10 matching pair-panel fields and 22 matching complete-history fields.

The input contains the callable and non-view function sets of 190 implementations. Function selectors are replaced by local integers through a one-to-one mapping, which preserves equality and set differences. Implementation identifiers, proxy records and address groups use separate local numberings. The 100 selected pairs retain their old/new implementation and proxy grouping. Each of the 71 direct records retains its ordered implementation sequence, score ingredients, original all-function comparison scores and optional address group. These are projections of the public v11.0 evidence. Contract addresses, names, function signatures and administrative tests are absent.

The portable calculation starts with the selected records. To verify their selection from the full frame and the derivation of the local function sets from canonically encoded ABI signatures, the build command needs the public v11.0 archive and the scientific Python environment specified in the parent directory:

    python build_input.py /path/to/replication_artifact_v11_github.zip rebuilt.json.gz
    python verify.py --input rebuilt.json.gz

The builder checks each of the 200 end-point ABI files against its frozen SHA-256 digest. It applies the same direct-history coverage and score eligibility rules as the full-archive calculation and assigns deterministic local integers. The portable input's 100 selected transitions and its set of covered direct records answer different questions. Neither panel estimates population prevalence.
