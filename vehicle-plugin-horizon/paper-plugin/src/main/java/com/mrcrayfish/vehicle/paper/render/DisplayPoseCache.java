package com.mrcrayfish.vehicle.paper.render;

import io.papermc.paper.entity.TeleportFlag;
import org.bukkit.Location;
import org.bukkit.entity.Display;
import org.bukkit.util.Transformation;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.IdentityHashMap;
import java.util.Map;

/** Per-rig snapshots: only skip updates when all values used by that update agree.
 * Visual item, visibility and lighting metadata are deliberately managed separately. */
final class DisplayPoseCache {
    record TransformPose(Vector3f translation, Quaternionf left, Vector3f scale, Quaternionf right) {
        static TransformPose snapshot(Transformation t) {
            return new TransformPose(new Vector3f(t.getTranslation()), new Quaternionf(t.getLeftRotation()),
                    new Vector3f(t.getScale()), new Quaternionf(t.getRightRotation()));
        }
    }
    record PositionPose(Location position, float yaw) {
        static PositionPose snapshot(Location location, float yaw) {
            return new PositionPose(location.clone(), yaw);
        }
    }
    private final Map<Display, PositionPose> positions = new IdentityHashMap<>();
    private final Map<Display, TransformPose> transformations = new IdentityHashMap<>();

    void move(Display display, Location location, float yaw) {
        PositionPose next = PositionPose.snapshot(location, yaw);
        if (!next.equals(positions.get(display))) {
            if (display.teleport(location, TeleportFlag.EntityState.RETAIN_PASSENGERS)) {
                display.setRotation(yaw, 0F);
                positions.put(display, next);
            }
        }
    }
    void place(Display display, Location location, float yaw, Transformation transformation) {
        move(display, location, yaw);
        TransformPose next = TransformPose.snapshot(transformation);
        if (!next.equals(transformations.get(display))) {
            display.setTransformation(transformation);
            transformations.put(display, next);
        }
    }
    void forget(Display display) {
        positions.remove(display);
        transformations.remove(display);
    }
}
