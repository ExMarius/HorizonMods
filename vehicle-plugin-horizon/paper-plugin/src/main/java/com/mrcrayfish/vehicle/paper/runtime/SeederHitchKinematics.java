package com.mrcrayfish.vehicle.paper.runtime;

/** Geometry for the experimental SUP-inspired seeder. This class neither
 * moves entities nor overrides collision resolution. A caller must re-solve
 * after collisions and refuse to claim an attached pose when obstructed. */
final class SeederHitchKinematics {
    // Authored Blockbench units, 16 per block. The preview faces -Z;
    // the Paper root follows its +Z pull direction like DiscHarrowKinematics.
    static final double PIVOT_Y = 6.5 / 16.0;
    static final double PIVOT_FORWARD = 4.0 / 16.0;
    static final double BAR_FORWARD = 18.6 / 16.0;
    static final double BAR_HEIGHT = 0.0;
    static final double BAR_LENGTH = Math.hypot(BAR_FORWARD, BAR_HEIGHT);
    private SeederHitchKinematics() {}

    static Result solve(double x, double z, float yaw, double groundY,
                        double hitchX, double hitchY, double hitchZ) {
        if (!Double.isFinite(x) || !Double.isFinite(z) || !Float.isFinite(yaw)
                || !Double.isFinite(groundY) || !Double.isFinite(hitchX)
                || !Double.isFinite(hitchY) || !Double.isFinite(hitchZ)) return null;
        double dy = hitchY - groundY - PIVOT_Y;
        if (Math.abs(dy) > BAR_LENGTH) return null;
        double angle = Math.toRadians(yaw);
        double pivotX = x - Math.sin(angle) * PIVOT_FORWARD;
        double pivotZ = z + Math.cos(angle) * PIVOT_FORWARD;
        double dx = hitchX - pivotX, dz = hitchZ - pivotZ;
        // A vertical bar has no unique horizontal heading; preserve the current one.
        float nextYaw = Math.hypot(dx, dz) < 1e-8 ? yaw
                : (float) Math.toDegrees(Math.atan2(-dx, dz));
        double pitch = Math.asin(dy / BAR_LENGTH) - Math.atan2(BAR_HEIGHT, BAR_FORWARD);
        double horizontal = BAR_FORWARD * Math.cos(pitch) - BAR_HEIGHT * Math.sin(pitch);
        double direction = Math.toRadians(nextYaw);
        double radius = PIVOT_FORWARD + horizontal;
        return new Result(hitchX + Math.sin(direction) * radius,
                hitchZ - Math.cos(direction) * radius, nextYaw, (float) Math.toDegrees(pitch));
    }
    record Result(double x, double z, float yaw, float pitch) {}
}
