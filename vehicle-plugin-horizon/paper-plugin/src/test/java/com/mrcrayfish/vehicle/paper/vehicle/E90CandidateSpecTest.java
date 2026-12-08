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
        assertEquals(1, e90.seats().stream().filter(LandVehicleSpec.Seat::driver).count());
        assertEquals(4, e90.wheels().size());
        assertEquals(2, e90.wheels().stream().filter(LandVehicleSpec.Wheel::front).count());
        assertNotNull(e90.steering());
        assertEquals("sports_car_steering_wheel", e90.steering().model());
    }
}
