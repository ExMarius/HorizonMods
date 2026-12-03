package com.mrcrayfish.vehicle.paper.render;

import org.bukkit.Location;
import org.bukkit.entity.Display;
import org.bukkit.util.Transformation;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.junit.jupiter.api.Test;

import java.lang.reflect.Proxy;
import static org.junit.jupiter.api.Assertions.*;

class DisplayPoseCacheTest {
    private static class Calls {
        int teleports, rotations, transforms;
        Display display() {
            return (Display) Proxy.newProxyInstance(Display.class.getClassLoader(), new Class<?>[]{Display.class},
                    (proxy, method, args) -> {
                        switch (method.getName()) {
                            case "teleport" -> { teleports++; return true; }
                            case "setRotation" -> rotations++;
                            case "setTransformation" -> transforms++;
                            case "hashCode" -> { return System.identityHashCode(proxy); }
                            case "equals" -> { return proxy == args[0]; }
                            default -> throw new AssertionError("Unexpected call " + method.getName());
                        }
                        return null;
                    });
        }
    }
    @Test void stationaryMotionAndAnimationAreHandledIndependently() {
        var calls = new Calls(); var display = calls.display(); var cache = new DisplayPoseCache();
        var location = new Location(null, 1, 2, 3, 30, 0);
        var translation = new Vector3f(1, 2, 3);
        var rotation = new Quaternionf(); var scale = new Vector3f(1); var right = new Quaternionf();
        var transform = new Transformation(translation, rotation, scale, right);
        cache.place(display, location, 30, transform);
        cache.place(display, location, 30, transform);
        assertEquals(1, calls.teleports); assertEquals(1, calls.rotations); assertEquals(1, calls.transforms);
        location.add(1, 0, 0);
        cache.place(display, location, 30, transform);
        assertEquals(2, calls.teleports); assertEquals(1, calls.transforms);
        rotation.rotateX(.2F);
        transform = new Transformation(translation, rotation, scale, right);
        cache.place(display, location, 30, transform);
        assertEquals(2, calls.teleports); assertEquals(2, calls.transforms);
        scale.x = 2;
        transform = new Transformation(translation, rotation, scale, right);
        cache.place(display, location, 30, transform);
        assertEquals(3, calls.transforms);
        cache.place(display, location, 40, transform);
        assertEquals(3, calls.teleports);
        cache.forget(display);
        cache.place(display, location, 40, transform);
        assertEquals(4, calls.teleports); assertEquals(4, calls.transforms);
    }
    @Test void eachEntityHasIndependentSnapshots() {
        var first = new Calls(); var second = new Calls(); var cache = new DisplayPoseCache();
        var location = new Location(null, 0, 0, 0);
        var t = new Transformation(new Vector3f(), new Quaternionf(), new Vector3f(1), new Quaternionf());
        cache.place(first.display(), location, 0, t);
        cache.place(second.display(), location, 0, t);
        assertEquals(1, first.transforms); assertEquals(1, second.transforms);
    }
}
