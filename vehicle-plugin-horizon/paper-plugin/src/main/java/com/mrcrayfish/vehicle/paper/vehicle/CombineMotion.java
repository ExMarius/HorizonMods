package com.mrcrayfish.vehicle.paper.vehicle;

import org.bukkit.util.Vector;

/** Two-axle kinematics for CL1000. This is a server-side approximation, not tire physics. */
final class CombineMotion {
    private CombineMotion() {}
    record Step(Vector displacement, Vector heading) {}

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
