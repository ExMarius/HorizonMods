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

    /** Reduce high-speed rear-steer input to avoid sudden spins. */
    static float steeringLimit(double speedBps, double speedLimit) {
        if (!Double.isFinite(speedBps) || !Double.isFinite(speedLimit) || speedLimit <= 0D) return 45F;
        double fraction = Math.max(0D, Math.min(1D, Math.abs(speedBps) / speedLimit));
        return (float) (45D - 29D * fraction);
    }

    /** Rotation from signed ground travel and the model's wheel radius. */
    static float wheelRotationDelta(double distance, double radius) {
        if (!Double.isFinite(distance) || !Double.isFinite(radius) || radius <= 0D) return 0F;
        return (float) -Math.toDegrees(distance / radius);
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
