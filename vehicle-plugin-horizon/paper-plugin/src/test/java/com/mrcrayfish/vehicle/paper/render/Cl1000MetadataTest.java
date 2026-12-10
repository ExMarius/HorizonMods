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
        assertEquals(22, Cl1000Parts.PARTS.size());
        assertEquals(22, Cl1000Parts.PARTS.stream().map(Cl1000Parts.Part::item).distinct().count());
        Set<String> parts = Cl1000Parts.PARTS.stream().map(Cl1000Parts.Part::bone).collect(Collectors.toSet());
        assertTrue(parts.containsAll(Set.of("body", "header_assembly", "reel", "unloading_auger", "wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr", "seat_driver")));
    }
    @Test void paintSwitchesAllPartModelsAndNullRestoresOriginal() {
        for (var part : Cl1000Parts.PARTS) {
            assertEquals(part.item(), Cl1000Rig.paintModelName(part.item(), null));
            assertEquals(part.item() + "_paint", Cl1000Rig.paintModelName(part.item(), 0x12AB34));
        }
    }
    @Test void stationaryAnchorSnapshotOnlyChangesWithActualPose() {
        var at = new org.bukkit.Location(null, 1, 2, 3, 40, 0);
        var translation = new org.joml.Vector3f(1, 2, 3);
        var rotation = new org.joml.Quaternionf();
        var scale = new org.joml.Vector3f(1);
        var right = new org.joml.Quaternionf();
        var snapshot = LandVehicleRig.CombineAnchorPose.snapshot(at, 40, translation, rotation, scale, right);
        assertEquals(snapshot, LandVehicleRig.CombineAnchorPose.snapshot(at, 40, translation, rotation, scale, right));
        at.add(1, 0, 0);
        assertNotEquals(snapshot, LandVehicleRig.CombineAnchorPose.snapshot(at, 40, translation, rotation, scale, right));
        at.subtract(1, 0, 0);
        translation.x += 1;
        assertNotEquals(snapshot, LandVehicleRig.CombineAnchorPose.snapshot(at, 40, translation, rotation, scale, right));
        translation.x -= 1;
        rotation.rotateY(.1F);
        assertNotEquals(snapshot, LandVehicleRig.CombineAnchorPose.snapshot(at, 40, translation, rotation, scale, right));
    }
    @Test void combineHasOneInteractionAndNoExtraBodyPartsInSpec() {
        var spec = LandVehicleSpec.byId("cl1000");
        assertEquals(22, Cl1000Parts.PARTS.size());
        assertNull(spec.engine());
        assertNull(spec.steering());
        assertFalse(spec.canTowTrailers());
        assertNull(spec.mopedParts());
        assertTrue(spec.bodyParts().isEmpty());
        assertEquals(1, spec.seats().size());
        // The rig creates 22 visible displays, one empty seat anchor and
        // one Interaction; the Pig carrier exists only for a mounted rider.
    }
    @Test void parkedPoseCacheInvalidatesForMovementAndArticulation() {
        var world = java.util.UUID.randomUUID();
        var still = new Cl1000Rig.Pose(world, 1, 2, 3, 10, 0, 0, 0, 1, -16, 0, 0, 0, 0, 0);
        assertEquals(still, new Cl1000Rig.Pose(world, 1, 2, 3, 10, 0, 0, 0, 1, -16, 0, 0, 0, 0, 0));
        assertNotEquals(still, new Cl1000Rig.Pose(world, 2, 2, 3, 10, 0, 0, 0, 1, -16, 0, 0, 0, 0, 0));
        assertNotEquals(still, new Cl1000Rig.Pose(world, 1, 2, 3, 11, 0, 0, 0, 1, -16, 0, 0, 0, 0, 0));
        assertNotEquals(still, new Cl1000Rig.Pose(world, 1, 2, 3, 10, 0, 0, 0, 1, -15, 0, 0, 0, 0, 0));
        assertNotEquals(still, new Cl1000Rig.Pose(world, 1, 2, 3, 10, 0, 0, 0, 1, -16, 1, 0, 0, 0, 0));
        assertNotEquals(still, new Cl1000Rig.Pose(world, 1, 2, 3, 10, 0, 0, 0, 1, -16, 0, 1, 0, 0, 0));
        assertNotEquals(still, new Cl1000Rig.Pose(world, 1, 2, 3, 10, 0, 0, 0, 1, -16, 0, 0, 1, 0, 0));
        assertNotEquals(still, new Cl1000Rig.Pose(world, 1, 2, 3, 10, 0, 0, 0, 1, -16, 0, 0, 0, 0, 1));
        assertNotEquals(still, new Cl1000Rig.Pose(java.util.UUID.randomUUID(), 1, 2, 3, 10, 0, 0, 0, 1, -16, 0, 0, 0, 0, 0));
    }
    @Test void frontFixedPieceFollowsHeaderWithoutSpinningWhileReelRotates() {
        var header = new org.joml.Quaternionf().rotateX(.27F);
        var fixedA = Cl1000Rig.headerChildRotation("intake_auger", header, 0F);
        var fixedB = Cl1000Rig.headerChildRotation("intake_auger", header, 125F);
        assertEquals(header, fixedA);
        assertEquals(fixedA, fixedB);
        assertNotEquals(fixedA, Cl1000Rig.headerChildRotation("reel", header, 125F));
        assertEquals(new org.joml.Quaternionf().rotateX(.27F), header); // no mutation
    }
    @Test void fixedBodyAndSeatStayStillWhileHeaderReelPipeAndWheelsArticulate() {
        var header = new org.joml.Quaternionf().rotateX(.25F);
        var identity = new org.joml.Quaternionf();
        for (String bone : new String[] {"body", "seat_driver"}) {
            assertEquals(identity, Cl1000Rig.boneAnimation(bone, header, (float) Math.toRadians(-90), 110, 100, 80, 20));
        }
        assertEquals(header, Cl1000Rig.boneAnimation("header_assembly", header, (float) Math.toRadians(-90), 110, 100, 80, 20));
        assertEquals(header, Cl1000Rig.boneAnimation("intake_auger", header, (float) Math.toRadians(-90), 110, 100, 80, 20));
        for (String bone : new String[] {"reel", "unloading_auger", "wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr"}) {
            assertNotEquals(identity, Cl1000Rig.boneAnimation(bone, header, (float) Math.toRadians(-90), 110, 100, 80, 20), bone);
        }
    }
    @Test void extractedBoneAnimationMatchesPreviousFormulas() {
        var header = new org.joml.Quaternionf().rotateX(.27925268F);
        for (float v : new float[] {-180F, -30F, 0F, 25F, 100F, 360F}) {
            float radians = (float) Math.toRadians(v);
            float pipe = (float) Math.toRadians(-Math.max(0F, Math.min(90F, v)));
            var expectedPipe = new org.joml.Quaternionf().rotateY(pipe);
            var expectedFront = new org.joml.Quaternionf().rotateX(radians);
            var expectedRear = new org.joml.Quaternionf().rotateY((float) Math.toRadians(Math.max(-45F, Math.min(45F, -v)))).rotateX(radians);
            assertEquals(expectedPipe, Cl1000Rig.boneAnimation("unloading_auger", header, pipe, v, v, v, v));
            assertEquals(expectedFront, Cl1000Rig.boneAnimation("wheel_fl", header, pipe, v, v, v, v));
            assertEquals(expectedRear, Cl1000Rig.boneAnimation("wheel_rl", header, pipe, v, v, v, v));
            assertEquals(new org.joml.Quaternionf(header).rotateX(radians), Cl1000Rig.boneAnimation("reel", header, pipe, v, v, v, v));
        }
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
