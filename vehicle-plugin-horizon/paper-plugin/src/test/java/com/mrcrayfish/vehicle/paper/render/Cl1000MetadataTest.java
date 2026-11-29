package com.mrcrayfish.vehicle.paper.render;

import org.junit.jupiter.api.Test;
import com.mrcrayfish.vehicle.paper.vehicle.LandVehicleSpec;
import java.util.Set;
import java.util.stream.Collectors;
import static org.junit.jupiter.api.Assertions.*;

/** Checks code and generated part metadata, not actual rendering in a client. */
class Cl1000MetadataTest {
    @Test void registeredModelHasAllRequiredArticulations() {
        assertNotNull(LandVehicleSpec.byId("cl1000"));
        assertEquals(1, LandVehicleSpec.byId("cl1000").seats().size());
        assertEquals(81, Cl1000Parts.PARTS.size());
        assertEquals(81, Cl1000Parts.PARTS.stream().map(Cl1000Parts.Part::item).distinct().count());
        Set<String> parts = Cl1000Parts.PARTS.stream().map(Cl1000Parts.Part::bone).collect(Collectors.toSet());
        assertTrue(parts.containsAll(Set.of("body", "header_assembly", "intake_auger", "reel", "unloading_auger", "wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr", "seat_driver")));
    }
    @Test void distantDetailsExcludeStructuralAndAnimatedCore() {
        assertEquals(21, Cl1000Rig.DISTANT_HIDDEN_DETAILS.size());
        var details = Cl1000Parts.PARTS.stream()
                .filter(p -> Cl1000Rig.DISTANT_HIDDEN_DETAILS.contains(p.item())).toList();
        assertEquals(21, details.size());
        assertTrue(details.stream().allMatch(p -> p.bone().equals("body") || p.bone().equals("header_assembly")));
        assertTrue(details.stream().noneMatch(p -> p.rotationX() == 0F && p.rotationY() == 0F && p.rotationZ() == 0F));
        assertEquals(28F / 64F, Cl1000Rig.DETAIL_VIEW_RANGE);
        assertEquals(60, Cl1000Parts.PARTS.size() - details.size());
    }
    @Test void parkedPoseCacheInvalidatesForMovementAndArticulation() {
        var world = java.util.UUID.randomUUID();
        var still = new Cl1000Rig.Pose(world, 1, 2, 3, 10, 0, 0, 0, 1, -16, 0, 0, 0, 0, 0, 0);
        assertEquals(still, new Cl1000Rig.Pose(world, 1, 2, 3, 10, 0, 0, 0, 1, -16, 0, 0, 0, 0, 0, 0));
        assertNotEquals(still, new Cl1000Rig.Pose(world, 2, 2, 3, 10, 0, 0, 0, 1, -16, 0, 0, 0, 0, 0, 0));
        assertNotEquals(still, new Cl1000Rig.Pose(world, 1, 2, 3, 11, 0, 0, 0, 1, -16, 0, 0, 0, 0, 0, 0));
        assertNotEquals(still, new Cl1000Rig.Pose(world, 1, 2, 3, 10, 0, 0, 0, 1, -15, 0, 0, 0, 0, 0, 0));
        assertNotEquals(still, new Cl1000Rig.Pose(world, 1, 2, 3, 10, 0, 0, 0, 1, -16, 1, 0, 0, 0, 0, 0));
        assertNotEquals(still, new Cl1000Rig.Pose(world, 1, 2, 3, 10, 0, 0, 0, 1, -16, 0, 1, 0, 0, 0, 0));
        assertNotEquals(still, new Cl1000Rig.Pose(world, 1, 2, 3, 10, 0, 0, 0, 1, -16, 0, 0, 0, 1, 0, 0));
        assertNotEquals(still, new Cl1000Rig.Pose(world, 1, 2, 3, 10, 0, 0, 0, 1, -16, 0, 0, 0, 0, 0, 1));
        assertNotEquals(still, new Cl1000Rig.Pose(java.util.UUID.randomUUID(), 1, 2, 3, 10, 0, 0, 0, 1, -16, 0, 0, 0, 0, 0, 0));
    }
    @Test void worldRotationMatchesExistingRigCoordinatesAtAnyYaw() {
        var chassis = new org.joml.Quaternionf().rotateX(.2F);
        var pivot = new org.joml.Vector3f(1.2F, 2.3F, -3.4F);
        var model = new org.joml.Quaternionf(chassis).rotateY((float) Math.PI);
        var local = model.transform(new org.joml.Vector3f(pivot));
        for (float yaw : new float[] {0F, .1F, 30F, 90F, 179.9F, -179.9F, -90F}) {
            double a = Math.toRadians(yaw);
            var actual = Cl1000Rig.worldFacing(yaw, chassis).transform(new org.joml.Vector3f(pivot));
            assertEquals(local.x * Math.cos(a) - local.z * Math.sin(a), actual.x, .002);
            assertEquals(local.y, actual.y, .002);
            assertEquals(local.x * Math.sin(a) + local.z * Math.cos(a), actual.z, .002);
        }
    }

    @Test void quaternionsStayContinuousAcrossYawAndSpinWrapping() {
        var before = Cl1000Rig.worldFacing(179.9F, new org.joml.Quaternionf());
        var after = Cl1000Rig.continuous(Cl1000Rig.worldFacing(-179.9F, new org.joml.Quaternionf()), before);
        float dot = before.x * after.x + before.y * after.y + before.z * after.z + before.w * after.w;
        assertTrue(dot > .999F);
        var preciseA = Cl1000Rig.worldFacing(.1F, new org.joml.Quaternionf());
        var preciseB = Cl1000Rig.worldFacing(.2F, new org.joml.Quaternionf());
        assertNotEquals(preciseA.y, preciseB.y);
    }

}
