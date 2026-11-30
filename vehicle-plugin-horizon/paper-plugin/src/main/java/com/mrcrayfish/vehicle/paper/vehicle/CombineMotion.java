package com.mrcrayfish.vehicle.paper.vehicle;

import org.bukkit.util.Vector;

/** Two-axle kinematics for CL1000. This is a server-side approximation, not tire physics. */
final class CombineMotion {
    private CombineMotion() {}
    record Step(Vector displacement, Vector heading) {}

    /** HUD has a configurable cosmetic multiplier; cap actual bps accordingly. */
    static double speedLimit(double displayFactor) {
        if (!Double.isFinite(displayFactor) || displayFactor <= 0D) displayFactor = 1.75D;
        return 50D / (3.6D * displayFactor);
    }

    /** Limit lateral acceleration as speed rises, while keeping a tight
     * turning circle for slow field manoeuvres. No claim of tire simulation. */
    static float steeringLimit(double speedBps, double speedLimit, boolean reverse) {
        // Reverse retains the setting the player approved. Forward uses a
        // larger turning circle and a lower lateral acceleration limit.
        float maximum = reverse ? 40F : 32F;
        if (!Double.isFinite(speedBps) || !Double.isFinite(speedLimit) || speedLimit <= 0D) return maximum;
        double speed = Math.abs(speedBps);
        if (speed < 0.01D) return maximum;
        double wheelbase = (4.58166D + 48.68009D) * LandVehicleSpec.CL1000_SCALE / 16D;
        double lateralAcceleration = reverse ? 1.4D : 0.8D;
        double angle = Math.toDegrees(Math.atan(lateralAcceleration * wheelbase / (speed * speed)));
        return (float) Math.max(0D, Math.min(maximum, angle));
    }

    /** Use actual travel rather than the pressed pedal when coasting or braking. */
    static boolean reverseTravel(Vector forward, Vector motion, float throttle) {
        double signed = forward.getX() * motion.getX() + forward.getZ() * motion.getZ();
        return Math.abs(signed) > 1.0E-5D ? signed < 0D : throttle < 0F;
    }

    /** Preserve only the part of the planned turn supported by actual travel. */
    static double collisionTurnFraction(Vector requested, Vector allowed) {
        double lengthSquared = requested.getX() * requested.getX() + requested.getZ() * requested.getZ();
        if (lengthSquared < 1.0E-12D) return 0D;
        double projection = (requested.getX() * allowed.getX() + requested.getZ() * allowed.getZ()) / lengthSquared;
        return Math.max(0D, Math.min(1D, projection));
    }

    /** Rotation from signed ground travel and the model's wheel radius. */
    static float wheelRotationDelta(double distance, double radius) {
        if (!Double.isFinite(distance) || !Double.isFinite(radius) || radius <= 0D) return 0F;
        return (float) -Math.toDegrees(distance / radius);
    }

    /** Keep both translation and yaw from the same bounded kinematic step. */
    static Step boundedRearSteered(Vector position, Vector forward, Vector velocity,
                                  double frontOffset, double rearOffset, float steeringDegrees, double maxStep) {
        Vector boundedVelocity = velocity.clone();
        Step step = rearSteered(position, forward, boundedVelocity, frontOffset, rearOffset, steeringDegrees);
        for (int attempt = 0; attempt < 4; attempt++) {
            double horizontal = Math.hypot(step.displacement().getX(), step.displacement().getZ());
            if (horizontal <= maxStep || horizontal < 1.0E-12D) break;
            boundedVelocity.multiply(Math.max(0D, maxStep) / horizontal);
            step = rearSteered(position, forward, boundedVelocity, frontOffset, rearOffset, steeringDegrees);
        }
        return step;
    }

    static Step rearSteered(Vector position, Vector forward, Vector velocity,
                            double frontOffset, double rearOffset, float steeringDegrees) {
        // Integrate the non-steering front axle along an arc, not along a
        // sideways velocity left over from the previous tick. This is a
        // no-slip bicycle approximation; the rear axle still sweeps outward.
        double wheelbase = frontOffset - rearOffset;
        if (wheelbase <= 1.0E-6D) return new Step(velocity.clone().multiply(.05D), forward.clone());
        double distance = (velocity.getX() * forward.getX() + velocity.getZ() * forward.getZ()) * .05D;
        double angle = Math.toRadians(Math.max(-45F, Math.min(45F, steeringDegrees)));
        double turn = distance * Math.tan(angle) / wheelbase;
        double sin = Math.sin(turn), cos = Math.cos(turn);
        double along = Math.abs(turn) < 1.0E-8D ? distance : distance * sin / turn;
        double lateral = Math.abs(turn) < 1.0E-8D ? 0D : distance * (1D - cos) / turn;
        Vector right = new Vector(forward.getZ(), 0D, -forward.getX());
        Vector heading = forward.clone().multiply(cos).add(right.clone().multiply(sin));
        Vector front = position.clone().add(forward.clone().multiply(frontOffset))
                .add(forward.clone().multiply(along)).add(right.multiply(lateral));
        Vector next = front.subtract(heading.clone().multiply(frontOffset));
        next.setY(position.getY() + velocity.getY() * .05D);
        return new Step(next.subtract(position), heading);
    }
}
