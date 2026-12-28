# Conservative silhouette baseline (RGB > 18)

This archive belongs to the earlier model at commit `4e9bba4`. At that commit the two threshold runs shared the saved model, CAD meshes, cameras and support exclusions. The archived threshold `max(RGB) > 18` classified more dark surfaces as background.

The [starting model](../baseline/README.md) and all subsequent shape trials use the existing `max(RGB) > 10` rule. The current geometry differs from the geometry assessed here. See the [fixed-camera protocol](../../../docs/drone-overlay-comparison.md).
