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
        if (!Double.isFinite(speedBps) || !Double.isFinite(speedLimit) || speedLimit <= 0D) return 30F;
        double fraction = Math.max(0D, Math.min(1D, speedBps / speedLimit));
        return (float) (30D - 18D * fraction);
    }

    static Step rearSteered(Vector position, Vector forward, Vector velocity,
                            double frontOffset, double rearOffset, float steeringDegrees) {
        Vector front = position.clone().add(forward.clone().multiply(frontOffset));
        Vector rear = position.clone().add(forward.clone().multiply(rearOffset));
        front.add(velocity.clone().multiply(.05D));
        // Rear wheel steering is opposite to the steering input. The front is
        // the non-steering axle, so reconstruct the body root from that axle.
        double angle = Math.toRadians(-steeringDegrees);
        double cos = Math.cos(angle), sin = Math.sin(angle);
        Vector steered = new Vector(velocity.getX() * cos + velocity.getZ() * sin,
                velocity.getY(), velocity.getZ() * cos - velocity.getX() * sin);
        rear.add(steered.multiply(.05D));
        Vector heading = front.clone().subtract(rear);
        if (heading.lengthSquared() < 1.0E-8D) heading = forward.clone();
        else heading.normalize();
        Vector next = front.subtract(heading.clone().multiply(frontOffset));
        return new Step(next.subtract(position), heading);
    }
}
