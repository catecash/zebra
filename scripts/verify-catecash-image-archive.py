#!/usr/bin/env python3
"""Verify an OCI or Docker image archive before importing it on a node."""

import argparse
import hashlib
import json
import tarfile
from pathlib import Path


def digest(stream):
    value = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        value.update(chunk)
    return value.hexdigest()


def read_json(archive, name):
    member = archive.getmember(name)
    return json.load(archive.extractfile(member))


def verify_oci(archive, architecture):
    blobs = {}
    for member in archive.getmembers():
        if not member.isfile() or not member.name.startswith("blobs/sha256/"):
            continue
        expected = member.name.rsplit("/", 1)[1]
        if digest(archive.extractfile(member)) != expected:
            raise ValueError(f"OCI blob digest mismatch: {member.name}")
        blobs[expected] = member.name
    index = read_json(archive, "index.json")
    manifest = index
    for _ in range(3):
        if "config" in manifest:
            break
        descriptors = manifest.get("manifests", [])
        matching = [item for item in descriptors
                    if item.get("platform", {}).get("architecture") == architecture]
        if len(matching) == 1:
            selected = matching[0]
        elif len(descriptors) == 1 and not matching:
            selected = descriptors[0]
        else:
            raise ValueError("expected exactly one matching OCI image manifest")
        manifest_digest = selected["digest"].removeprefix("sha256:")
        manifest = read_json(archive, blobs[manifest_digest])
    if "config" not in manifest:
        raise ValueError("OCI index did not resolve to an image manifest")
    config_digest = manifest["config"]["digest"].removeprefix("sha256:")
    config = read_json(archive, blobs[config_digest])
    layer_digests = [layer["digest"].removeprefix("sha256:") for layer in manifest["layers"]]
    if not layer_digests or any(value not in blobs for value in layer_digests):
        raise ValueError("OCI manifest has missing layers")
    if config.get("architecture") != architecture:
        raise ValueError("image architecture mismatch")
    return len(blobs), config_digest


def verify_docker(archive, architecture):
    manifests = read_json(archive, "manifest.json")
    if len(manifests) != 1:
        raise ValueError("expected exactly one Docker image manifest")
    manifest = manifests[0]
    config_name = manifest["Config"]
    config = read_json(archive, config_name)
    config_digest = config_name.removesuffix(".json")
    if digest(archive.extractfile(archive.getmember(config_name))) != config_digest:
        raise ValueError("Docker image config digest mismatch")
    layers = manifest["Layers"]
    diff_ids = config["rootfs"]["diff_ids"]
    if not layers or len(layers) != len(diff_ids):
        raise ValueError("Docker layer count mismatch")
    for name, expected in zip(layers, diff_ids):
        if digest(archive.extractfile(archive.getmember(name))) != expected.removeprefix("sha256:"):
            raise ValueError(f"Docker layer digest mismatch: {name}")
    if config.get("architecture") != architecture:
        raise ValueError("image architecture mismatch")
    return len(layers), config_digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--architecture", required=True, choices=("arm64", "amd64"))
    args = parser.parse_args()
    with args.archive.open("rb") as source:
        if digest(source) != args.sha256:
            raise SystemExit("archive SHA-256 mismatch")
    with tarfile.open(args.archive) as archive:
        members = {member.name for member in archive.getmembers()}
        if "index.json" in members:
            count, image_id = verify_oci(archive, args.architecture)
        elif "manifest.json" in members:
            count, image_id = verify_docker(archive, args.architecture)
        else:
            raise SystemExit("unknown image archive format")
    print(f"verified {count} layers/blobs; image config sha256:{image_id}")


if __name__ == "__main__":
    main()
