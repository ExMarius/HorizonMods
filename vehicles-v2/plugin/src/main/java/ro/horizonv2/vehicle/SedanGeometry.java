package ro.horizonv2.vehicle;

import java.util.List;

import org.bukkit.Location;
import org.bukkit.World;
import org.bukkit.entity.ItemDisplay;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.bukkit.util.Transformation;

/**
 * Teleports the body + wheel displays so they follow the anchor,
 * and rotates the wheels (steer on the front axle, spin on all four).
 * Yaw convention: vanilla (0 = +z), forward = (-sin(yaw), 0, cos(yaw)).
 */
public final class SedanGeometry {
    private SedanGeometry() {
    }

    public static Location forwardOffset(Location base, double right, double forward) {
        double yaw = Math.toRadians(base.getYaw());
        double fx = -Math.sin(yaw), fz = Math.cos(yaw);   // forward
        double rx = Math.cos(yaw), rz = Math.sin(yaw);    // right
        World world = base.getWorld();
        return new Location(world,
                base.getX() + rx * right + fx * forward,
                base.getY(),
                base.getZ() + rz * right + fz * forward,
                base.getYaw(), 0.0F);
    }

    public static void placeAll(HorizonSedan car) {
        placeAll(car, 0.0F);
    }

    public static void placeAll(HorizonSedan car, float steerRadians) {
        Location base = car.anchor.getLocation();
        float yaw = car.yawDegrees;
        base = base.clone();
        base.setYaw(yaw);

        // Body: model origin sits on the ground, yaw follows the anchor.
        Location bodyAt = base.clone();
        bodyAt.setYaw(yaw);
        car.body.teleport(bodyAt);

        double wheelY = SedanFactory.WHEEL_RADIUS;
        List<double[]> offsets = List.of(
                new double[] {-SedanFactory.TRACK_HALF, SedanFactory.WHEEL_Z},
                new double[] { SedanFactory.TRACK_HALF, SedanFactory.WHEEL_Z},
                new double[] {-SedanFactory.TRACK_HALF, -SedanFactory.WHEEL_Z},
                new double[] { SedanFactory.TRACK_HALF, -SedanFactory.WHEEL_Z});
        List<ItemDisplay> wheels = List.of(car.wheelFrontLeft, car.wheelFrontRight,
                car.wheelRearLeft, car.wheelRearRight);
        boolean[] front = {true, true, false, false};
        for (int i = 0; i < 4; i++) {
            Location wheelAt = forwardOffset(base, offsets.get(i)[0], offsets.get(i)[1]);
            wheelAt.setY(base.getY() + wheelY);
            wheelAt.setYaw(yaw);
            wheels.get(i).teleport(wheelAt);
            Quaternionf spin = new Quaternionf().rotateX(car.wheelSpin);
            Quaternionf rotation = front[i]
                    ? new Quaternionf().rotateY(steerRadians).mul(spin)
                    : spin;
            wheels.get(i).setTransformation(new Transformation(
                    new Vector3f(0.0F, 0.0F, 0.0F), rotation, new Vector3f(1.0F, 1.0F, 1.0F),
                    new Quaternionf()));
        }
    }
}
