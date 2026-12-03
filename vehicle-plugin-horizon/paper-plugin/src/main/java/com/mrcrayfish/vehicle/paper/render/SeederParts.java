package com.mrcrayfish.vehicle.paper.render;

import java.util.List;

/** Generated from the realistic seeder candidate; client testing is required. */
final class SeederParts {
    private SeederParts() {}
    static final float DISPLAY_SCALE = 8.0F;
    record Part(String item, String bone, float x, float y, float z, float rx, float ry, float rz) {}
    static final List<Part> PARTS = List.of(
        new Part("semanatoare_realista_cadru_si_buncar","cadru_si_buncar",0.00000000F,0.00000000F,0.00000000F,0.00000000F,0.00000000F,0.00000000F),
        new Part("semanatoare_realista_bara_articulata","bara_articulata",0.00000000F,6.50000000F,-4.00000000F,0.00000000F,0.00000000F,0.00000000F),
        new Part("semanatoare_realista_roata_stanga","roata_stanga",-30.00000000F,5.50000000F,0.00000000F,0.00000000F,0.00000000F,0.00000000F),
        new Part("semanatoare_realista_roata_dreapta","roata_dreapta",30.00000000F,5.50000000F,0.00000000F,0.00000000F,0.00000000F,0.00000000F),
        new Part("semanatoare_realista_picior_sprijin","picior_sprijin",14.00000000F,7.00000000F,-5.00000000F,0.00000000F,0.00000000F,0.00000000F)
    );
}
