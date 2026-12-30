from typing import Literal

# How a prompt reaches the model: in the request that carries the task, or as the body of an artifact.
Delivery = Literal["request", "artifact_body"]

# What a leaf is, decided by the roster (`PipelineSchema.locus_kind`), and so how a surface draws it.
type LeafKind = Literal["prompt", "shots", "config"]


def visibility_of(delivery: Delivery) -> Literal["eager", "on_demand"]:
    """Always seen, or reached only if the model opens the artifact (`connectors/harbor.py::_skill_opened`)."""
    return "on_demand" if delivery == "artifact_body" else "eager"
