package com.mrcrayfish.vehicle.paper.vehicle;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

/** Unit checks only: no live server, crop events, inventory, persistence, or client. */
class CombineMechanismsTest {
    @Test void headerRateThresholdAndRotationRates() {
        CombineController c = new CombineController();
        assertEquals(1200, c.capacity());
        assertEquals(-16F, c.header());
        c.toggleWork();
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
        c.toggleWork();
        float reel = c.reel(), auger = c.auger();
        assertFalse(c.advanceMechanisms(true, true));
        assertEquals(-2.5F, c.header(), .0001F);
        assertEquals(reel, c.reel(), .0001F);
        assertEquals(auger, c.auger(), .0001F);
    }

    @Test void openedOutletMatchesSourceNozzleAndTracksVehicleYaw() {
        var root = new org.bukkit.Location(null, 10, 20, 30, 0, 0);
        var outlet = CombineController.pipeOutlet(root, 90F);
        assertEquals(16.841581, outlet.getX(), .0001);
        assertEquals(23.727965, outlet.getY(), .0001);
        assertEquals(28.509387, outlet.getZ(), .0001);
        root.setYaw(90);
        outlet = CombineController.pipeOutlet(root, 90F);
        assertEquals(11.490613, outlet.getX(), .0001);
        assertEquals(36.841581, outlet.getZ(), .0001);
    }

    @Test void departureDoesNotRestartThreshing() {
        CombineController c = new CombineController();
        c.toggleWork();
        for (int i=0; i<7; i++) c.advanceMechanisms(true, true);
        assertFalse(c.advanceMechanisms(false, true));
        float reel = c.reel();
        assertFalse(c.advanceMechanisms(true, true));
        assertEquals(reel, c.reel(), .0001F);
    }
}
