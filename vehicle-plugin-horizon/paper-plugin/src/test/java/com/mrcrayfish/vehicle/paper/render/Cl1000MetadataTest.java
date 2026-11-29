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
        assertEquals(96, Cl1000Parts.PARTS.size());
        assertEquals(96, Cl1000Parts.PARTS.stream().map(Cl1000Parts.Part::item).distinct().count());
        Set<String> parts = Cl1000Parts.PARTS.stream().map(Cl1000Parts.Part::bone).collect(Collectors.toSet());
        assertTrue(parts.containsAll(Set.of("body", "header_assembly", "intake_auger", "reel", "unloading_auger", "wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr", "seat_driver")));
    }
}
