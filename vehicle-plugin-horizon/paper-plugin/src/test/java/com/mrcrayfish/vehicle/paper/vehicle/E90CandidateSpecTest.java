package com.mrcrayfish.vehicle.paper.vehicle;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

/** Candidate integration contract; client visual tests are still mandatory. */
class E90CandidateSpecTest {
    @Test
    void e90IsSeparateAndSportsCarIsUnchanged() {
        LandVehicleSpec e90 = LandVehicleSpec.byId("horizon_bmw_e90");
        assertSame(LandVehicleSpec.HORIZON_BMW_E90, e90);
        assertSame(LandVehicleSpec.SPORTS_CAR, LandVehicleSpec.byId("sports_car"));
        assertEquals(5, e90.seats().size());
        var police = LandVehicleSpec.DACIA_LOGAN_POLICE;
        for (int i=0; i<e90.seats().size(); i++) {
            float expected = police.seats().get(i < 2 ? 0 : 2).sourceOffset().y();
            assertEquals(expected, e90.seats().get(i).sourceOffset().y(), 0.000001F);
        }
        float policeSpacing = police.seats().get(0).sourceOffset().z() - police.seats().get(2).sourceOffset().z();
        float e90Spacing = e90.seats().get(0).sourceOffset().z() - e90.seats().get(2).sourceOffset().z();
        assertEquals(policeSpacing, e90Spacing, 0.000001F);
        assertEquals(1, e90.seats().stream().filter(LandVehicleSpec.Seat::driver).count());
        assertEquals(4, e90.wheels().size());
        assertEquals(2, e90.wheels().stream().filter(LandVehicleSpec.Wheel::front).count());
        assertNotNull(e90.steering());
        assertEquals("sports_car_steering_wheel", e90.steering().model());
    }
}
