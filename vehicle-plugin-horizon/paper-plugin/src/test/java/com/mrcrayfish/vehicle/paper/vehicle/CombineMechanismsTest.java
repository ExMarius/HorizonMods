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
        assertEquals(-Math.toDegrees(.35), c.auger(), .0001);
        assertTrue(c.advanceMechanisms(true, true));
        assertTrue(c.advanceMechanisms(true, true));
        assertEquals(0F, c.header(), .0001F);
        c.observeCrops(true, false);
        c.observeCrops(true, false);
        c.observeCrops(true, false);
        float reel = c.reel(), auger = c.auger();
        assertFalse(c.advanceMechanisms(true, true));
        assertEquals(-2.5F, c.header(), .0001F);
        assertEquals(reel, c.reel(), .0001F);
        assertEquals(auger, c.auger(), .0001F);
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
        assertEquals(30F, CombineMotion.steeringLimit(0, limit), 1e-6);
        assertEquals(12F, CombineMotion.steeringLimit(limit, limit), 1e-6);
        assertEquals(12F, CombineMotion.steeringLimit(2 * limit, limit), 1e-6);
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
        assertEquals(10, frontAfter.getX(), 1e-8);
        assertEquals(20 + front + .2, frontAfter.getZ(), 1e-8);
        var stopped = CombineMotion.rearSteered(position, forward, new org.bukkit.util.Vector(), front, rear, 30);
        assertEquals(0, stopped.displacement().length(), 1e-8);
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
