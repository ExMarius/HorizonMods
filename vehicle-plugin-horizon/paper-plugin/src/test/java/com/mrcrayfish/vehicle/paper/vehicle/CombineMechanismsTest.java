package com.mrcrayfish.vehicle.paper.vehicle;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

/** Unit checks only: no live server, crop events, inventory, persistence, or client. */
class CombineMechanismsTest {
    @Test void headerRateThresholdAndRotationRates() {
        CombineController c = new CombineController();
        assertEquals(1200, c.capacity());
        assertEquals(-16F, c.header());
        c.observeCrops(true, true);
        for (int i = 0; i < 4; i++) assertFalse(c.advanceMechanisms(true, true));
        assertEquals(-6F, c.header(), .0001F);
        assertEquals(0F, c.reel(), .0001F);
        assertTrue(c.advanceMechanisms(true, true));
        assertEquals(-3.5F, c.header(), .0001F);
        assertEquals(-Math.toDegrees(.22), c.reel(), .0001);
        assertTrue(c.advanceMechanisms(true, true));
        assertTrue(c.advanceMechanisms(true, true));
        assertEquals(0F, c.header(), .0001F);
        c.observeCrops(true, false);
        c.observeCrops(true, false);
        c.observeCrops(true, false);
        float reel = c.reel();
        assertFalse(c.advanceMechanisms(true, true));
        assertEquals(-2.5F, c.header(), .0001F);
        assertEquals(reel, c.reel(), .0001F);
    }

    @Test void openedOutletMatchesSourceNozzleAndTracksVehicleYaw() {
        var root = new org.bukkit.Location(null, 10, 20, 30, 0, 0);
        var outlet = CombineController.pipeOutlet(root, 90F);
        assertEquals(15.190165, outlet.getX(), .0001);
        assertEquals(22.828111, outlet.getY(), .0001);
        assertEquals(28.869190, outlet.getZ(), .0001);
        root.setYaw(90);
        outlet = CombineController.pipeOutlet(root, 90F);
        assertEquals(11.130810, outlet.getX(), .0001);
        assertEquals(35.190165, outlet.getZ(), .0001);
    }

    @Test void combineSpeedAndSteeringBoundsTrackHudFactor() {
        double limit = CombineMotion.speedLimit(1.75);
        assertEquals(50D, limit * 3.6D * 1.75D, 1e-9);
        assertEquals(limit, CombineMotion.speedLimit(Double.NaN), 1e-9);
        assertEquals(40F, CombineMotion.steeringLimit(0, limit, true), 1e-6);
        assertEquals(40F, CombineMotion.steeringLimit(1, limit, true), 1e-6);
        assertEquals(32F, CombineMotion.steeringLimit(0, limit, false), 1e-6);
        double slow = CombineMotion.steeringLimit(4, limit, true);
        double fast = CombineMotion.steeringLimit(limit, limit, true);
        assertTrue(fast > 0 && fast < slow && slow < 40);
        assertEquals(fast, CombineMotion.steeringLimit(-limit, limit, true), 1e-6);
        double forwardFast = CombineMotion.steeringLimit(limit, limit, false);
        assertTrue(forwardFast < fast);
        double wheelbase = (4.58166D + 48.68009D) * LandVehicleSpec.CL1000_SCALE / 16D;
        assertTrue(limit * limit * Math.tan(Math.toRadians(fast)) / wheelbase <= 1.40001D);
        assertTrue(limit * limit * Math.tan(Math.toRadians(forwardFast)) / wheelbase <= .80001D);
        for (double speed : new double[] {0, 1, 2, 4, 8}) {
            double oldReverse = speed == 0 ? 40D : Math.min(40D, Math.toDegrees(Math.atan(1.4D * wheelbase / (speed * speed))));
            assertEquals(oldReverse, CombineMotion.steeringLimit(speed, limit, true), 1e-5);
        }
    }

    @Test void steeringDirectionUsesActualTravelBeforePedal() {
        var forward = new org.bukkit.util.Vector(0, 0, 1);
        assertTrue(CombineMotion.reverseTravel(forward, new org.bukkit.util.Vector(0, 0, -1), 1));
        assertFalse(CombineMotion.reverseTravel(forward, new org.bukkit.util.Vector(0, 0, 1), -1));
        assertTrue(CombineMotion.reverseTravel(forward, new org.bukkit.util.Vector(), -1));
        assertFalse(CombineMotion.reverseTravel(forward, new org.bukkit.util.Vector(), 1));
    }

    @Test void wheelRotationMatchesCircumferenceAndReverse() {
        assertEquals(-360F, CombineMotion.wheelRotationDelta(2 * Math.PI * .89, .89), .001F);
        assertEquals(360F, CombineMotion.wheelRotationDelta(-2 * Math.PI * .89, .89), .001F);
        assertEquals(0F, CombineMotion.wheelRotationDelta(1, 0), 0F);
        assertTrue(Math.abs(CombineMotion.wheelRotationDelta(1, .59)) > Math.abs(CombineMotion.wheelRotationDelta(1, .89)));
    }

    @Test void rearSteeringKeepsNonSteeringFrontAxleOnItsTravelPath() {
        var position = new org.bukkit.util.Vector(10, 0, 20);
        var forward = new org.bukkit.util.Vector(0, 0, 1);
        var velocity = new org.bukkit.util.Vector(0, 0, 4);
        double front = .3, rear = -3.3;
        var straight = CombineMotion.rearSteered(position, forward, velocity, front, rear, 0);
        assertEquals(0, straight.displacement().getX(), 1e-8);
        assertEquals(.2, straight.displacement().getZ(), 1e-8);
        var left = CombineMotion.rearSteered(position, forward, velocity, front, rear, 30);
        var right = CombineMotion.rearSteered(position, forward, velocity, front, rear, -30);
        assertEquals(-left.heading().getX(), right.heading().getX(), 1e-8);
        assertEquals(left.heading().getZ(), right.heading().getZ(), 1e-8);
        assertNotEquals(0, left.heading().getX(), 1e-8);
        var frontAfter = position.clone().add(left.displacement()).add(left.heading().clone().multiply(front));
        double turn = .2 * Math.tan(Math.toRadians(30)) / (front - rear);
        assertEquals(10 + .2 * (1 - Math.cos(turn)) / turn, frontAfter.getX(), 1e-8);
        assertEquals(20 + front + .2 * Math.sin(turn) / turn, frontAfter.getZ(), 1e-8);
        // Sideways velocity must not drag the non-steering axle sideways.
        var lateral = CombineMotion.rearSteered(position, forward, new org.bukkit.util.Vector(2, 0, 4), front, rear, 30);
        assertEquals(left.heading().getX(), lateral.heading().getX(), 1e-8);
        assertEquals(left.displacement().getX(), lateral.displacement().getX(), 1e-8);
        var reverse = CombineMotion.rearSteered(position, forward, new org.bukkit.util.Vector(0, 0, -4), front, rear, 30);
        assertEquals(-left.heading().getX(), reverse.heading().getX(), 1e-8);
        var stopped = CombineMotion.rearSteered(position, forward, new org.bukkit.util.Vector(), front, rear, 30);
        assertEquals(0, stopped.displacement().length(), 1e-8);
    }

    @Test void collisionsCannotApplyAFullTurnWithoutTravel() {
        var requested = new org.bukkit.util.Vector(1, 0, 2);
        assertEquals(1D, CombineMotion.collisionTurnFraction(requested, requested.clone()), 1e-9);
        assertEquals(.5D, CombineMotion.collisionTurnFraction(requested, requested.clone().multiply(.5)), 1e-9);
        assertEquals(0D, CombineMotion.collisionTurnFraction(requested, new org.bukkit.util.Vector()), 1e-9);
        assertEquals(0D, CombineMotion.collisionTurnFraction(new org.bukkit.util.Vector(), requested), 1e-9);
    }

    @Test void cappedSteeringKeepsYawAndTranslationOnSameArc() {
        var origin = new org.bukkit.util.Vector(0, 0, 0);
        var forward = new org.bukkit.util.Vector(0, 0, 1);
        var velocity = new org.bukkit.util.Vector(0, 0, 8);
        var capped = CombineMotion.boundedRearSteered(origin, forward, velocity, .3, -3.3, 40, .1);
        assertTrue(Math.hypot(capped.displacement().getX(), capped.displacement().getZ()) <= .100000001);
        double turn = Math.atan2(capped.heading().getX(), capped.heading().getZ());
        double arcDistance = turn * 3.6 / Math.tan(Math.toRadians(40));
        var frontAfter = capped.displacement().clone().add(capped.heading().clone().multiply(.3));
        assertEquals(arcDistance * (1 - Math.cos(turn)) / turn, frontAfter.getX(), 1e-8);
        assertEquals(.3 + arcDistance * Math.sin(turn) / turn, frontAfter.getZ(), 1e-8);
        var stopped = CombineMotion.boundedRearSteered(origin, forward, velocity, .3, -3.3, 40, 0);
        assertEquals(0, stopped.displacement().length(), 1e-9);
        assertEquals(0, stopped.heading().getX(), 1e-9);
    }

    @Test void pipeProximityHasStableOpenAndCloseThresholds() {
        assertTrue(CombineController.pipeProximity(false, 4.0 * 4.0));
        assertFalse(CombineController.pipeProximity(false, 4.1 * 4.1));
        assertTrue(CombineController.pipeProximity(true, 4.1 * 4.1));
        assertFalse(CombineController.pipeProximity(true, 4.81 * 4.81));
        assertFalse(CombineController.pipeProximity(true, Double.NaN));
    }

    @Test void streamStopsAtLeastOneBlockAboveTrailerGround() {
        assertEquals(65, CombineController.grainStreamEndY(68, 64, 64.7), 1e-9);
        assertEquals(65.6, CombineController.grainStreamEndY(68, 64, 65.6), 1e-9);
        assertEquals(68, CombineController.grainStreamEndY(68, 64, 69), 1e-9);
    }

    @Test void automaticWorkStaysStableBetweenRowsAndStopsWhenIneligible() {
        CombineController c = new CombineController();
        c.observeCrops(true, true);
        for (int i = 0; i < 7; i++) c.advanceMechanisms(true, true);
        c.observeCrops(true, false);
        assertTrue(c.advanceMechanisms(true, true));
        c.observeCrops(true, false);
        assertTrue(c.advanceMechanisms(true, true));
        c.observeCrops(true, false);
        assertFalse(c.advanceMechanisms(true, true));
        c.observeCrops(true, true);
        c.observeCrops(false, true);
        assertFalse(c.advanceMechanisms(true, true));
    }

    @Test void departureDoesNotRestartThreshing() {
        CombineController c = new CombineController();
        c.observeCrops(true, true);
        for (int i=0; i<7; i++) c.advanceMechanisms(true, true);
        assertFalse(c.advanceMechanisms(false, true));
        float reel = c.reel();
        assertFalse(c.advanceMechanisms(true, true));
        assertEquals(reel, c.reel(), .0001F);
    }
}
