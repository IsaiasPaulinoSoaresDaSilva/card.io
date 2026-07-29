# AI engine — what it is, what it is not

> ⚠️ **The AI in this build is a deterministic placeholder, not a trained model.**
> It does not analyze any pixels. Every output is a suggestion that requires
> physician validation, and must never be presented as a clinical analysis.

## What is actually running today

`apps/api/app/ai/placeholder.py` → `PlaceholderEngine`.

For each study:

1. It hashes the `study_id` with **SHA-256**.
2. It maps bytes of the digest to: stenosis % per vessel (LM, LAD, LCX, RCA),
   plaque type, calcium score, high-risk-feature flag, per-vessel confidence.
3. It derives CAD-RADS from the maximum stenosis and an urgency level from the
   max stenosis + high-risk flag.

That is the *entire* algorithm. It is **deterministic** (same study → same
numbers) and has **zero relationship to the image content**.

### Why this design

Building a real validated coronary AI requires:

- A large annotated CCTA dataset (thousands of labeled studies).
- Model training on GPU (segmentation + classification, weeks of work).
- Clinical validation and regulatory approval (ANVISA / FDA SaMD path).

That work is out of scope for a prototype. So we built the **platform around
a clean swappable interface** instead, and made the placeholder transparently
fake. The platform (upload, async pipeline, viewer, findings, reports,
auth/RBAC, audit, i18n) is real and works today.

## The interface — how a real model plugs in

`apps/api/app/ai/base.py` defines the contract:

```python
class InferenceEngine(ABC):
    name: str
    version: str
    def predict(self, payload: InferenceInput) -> InferenceResult: ...
```

`InferenceInput` carries the study id and the object-storage keys of the
DICOM instances. `InferenceResult` returns per-vessel findings, CAD-RADS,
urgency, overall confidence, and a `raw_output` dict for heatmaps / Grad-CAM
references / raw scores.

`apps/api/app/ai/registry.py` selects the active engine. To swap in a real
model: implement `InferenceEngine`, register it in `_ENGINES`, set it active.
Nothing in the API, worker, or frontend has to change. The
`ai_predictions` table already records `model_name` and `model_version` for
traceability.

## What a real model would actually look like (M3 roadmap)

| Stage | Approach |
|------|------|
| Vessel segmentation | 3D U-Net via **MONAI** or **nnU-Net** on the CCTA volume |
| Lumen / wall analysis | classification on the centerline-extracted vessel |
| Plaque classification | calcified / non-calcified / mixed from HU distributions + learned features |
| Stenosis % | geometric measurement from segmented lumen |
| CAD-RADS | rule-based aggregation over per-segment stenosis (already in `placeholder.py`'s helper, can be reused) |
| Explainability | Grad-CAM / attention maps surfaced via the AI-overlay toggle the viewer already has |
| Runtime | PyTorch on GPU, with ONNX export + CPU fallback |

Datasets that the field uses for training/validation (none used here — listed
only as the kind of data a real version would need):

- **ImageCAS** — ~1,000 CCTAs with coronary artery segmentation labels.
- **ASOCA** — Automated Segmentation of Coronary Arteries challenge.
- **orCaScore** — coronary artery calcium scoring.
- Site-specific clinical data, properly de-identified and consented (LGPD).

## What we still wouldn't have, even after training

Even a competently trained model from these public datasets is **not** a
medical device until:

- Clinical performance is validated on a representative population
  (including subgroup / bias analysis).
- A formal QMS (ISO 13485) and software lifecycle (IEC 62304) wrap the build.
- Regulatory clearance is obtained (ANVISA in Brazil, FDA 510(k) / De Novo in
  the US, etc.).

See [COMPLIANCE.md](COMPLIANCE.md) and the [ROADMAP.md](ROADMAP.md) regulatory
section.

## Required wording in the product (do not soften)

Every surface that shows AI output must use non-definitive language. The
placeholder already enforces this in `placeholder.py::_describe()`:

- "Possible moderate stenosis…"
- "Findings may suggest calcified plaque…"
- "Requires physician confirmation."

Never replace these with definitive phrasing ("the patient has X"), even after
a real model is integrated, until the device is clinically validated and
regulated.
