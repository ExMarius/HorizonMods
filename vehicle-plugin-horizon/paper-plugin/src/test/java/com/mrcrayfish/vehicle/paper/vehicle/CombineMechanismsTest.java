package com.mrcrayfish.vehicle.paper.vehicle;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

/** Unit checks only: no live server, crop events, inventory, persistence, or client. */
class CombineMechanismsTest {
    @Test void headerRateThresholdAndRotationRates() {
        CombineController c = new CombineController();
        assertEquals(1200, c.capacity());
        assertEquals(-16F, c.header());
        c.toggleHeader(); c.toggleThresh();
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
        c.toggleHeader();
        assertTrue(c.advanceMechanisms(true, true));
        assertTrue(c.advanceMechanisms(true, true));
        float reel = c.reel(), auger = c.auger();
        assertFalse(c.advanceMechanisms(true, true));
        assertEquals(-7.5F, c.header(), .0001F);
        assertEquals(reel, c.reel(), .0001F);
        assertEquals(auger, c.auger(), .0001F);
    }

    @Test void departureDoesNotRestartThreshing() {
        CombineController c = new CombineController();
        c.toggleHeader(); c.toggleThresh();
        for (int i=0; i<7; i++) c.advanceMechanisms(true, true);
        assertFalse(c.advanceMechanisms(false, true));
        float reel = c.reel();
        assertFalse(c.advanceMechanisms(true, true));
        assertEquals(reel, c.reel(), .0001F);
    }
}
