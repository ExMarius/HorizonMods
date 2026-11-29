package com.mrcrayfish.vehicle.paper.render;

import java.util.List;

/** Generated CL1000 metadata; model units are 1/16 block, front is -Z.
 * Experimental pivots and grouping; not yet registered or verified in Minecraft.
 * Regenerate using cl1000/generate_paper_parts.py, not by editing this file.
 */
final class Cl1000Parts {
    private Cl1000Parts() {}
    static final float DISPLAY_SCALE = 8.0F;
    record Bone(String name, String parent, float x, float y, float z) {}
    record Part(String item, String bone, float rotationX, float rotationY, float rotationZ) {}
    static final List<Bone> BONES = List.of(
        new Bone("body", null, 0.00000000F, 0.00000000F, 0.00000000F),
        new Bone("header_assembly", "body", -0.58702000F, 11.85503000F, -16.49396000F),
        new Bone("reel", "header_assembly", -0.01432000F, 13.55393000F, -41.42103000F),
        new Bone("intake_auger", "header_assembly", -0.01432000F, 6.22949000F, -33.93261000F),
        new Bone("unloading_auger", "body", -13.14076000F, 43.92662000F, 16.49396000F),
        new Bone("wheel_fl", "body", -19.77271000F, 12.88591000F, 4.58166000F),
        new Bone("wheel_fr", "body", 19.17136000F, 12.88591000F, 4.58166000F),
        new Bone("wheel_rl", "body", -13.47293000F, 8.61924000F, 48.68009000F),
        new Bone("wheel_rr", "body", 14.01700000F, 8.61924000F, 48.68009000F),
        new Bone("seat_driver", "body", -0.60850000F, 37.73475000F, -0.72528000F)
    );
    static final List<Part> PARTS = List.of(
        new Part("combina_cereale_0000", "body", -135.00000000F, 45.00000000F, -90.00000000F),
        new Part("combina_cereale_0001", "body", -112.50000000F, 45.00000000F, -90.00000000F),
        new Part("combina_cereale_0002", "body", -90.00000000F, 45.00000000F, -90.00000000F),
        new Part("combina_cereale_0003", "body", -67.50000000F, 45.00000000F, -90.00000000F),
        new Part("combina_cereale_0004", "body", -45.00000000F, 45.00000000F, -90.00000000F),
        new Part("combina_cereale_0005", "body", 8.50000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0006", "body", 0.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0007", "body", 0.00000000F, -90.00000000F, 0.00000000F),
        new Part("combina_cereale_0008", "body", 0.00000000F, 90.00000000F, 0.00000000F),
        new Part("combina_cereale_0010", "body", 90.00000000F, -67.50000000F, -90.00000000F),
        new Part("combina_cereale_0011", "body", -90.00000000F, 67.50000000F, -90.00000000F),
        new Part("combina_cereale_0012", "body", 90.00000000F, -67.50000000F, 180.00000000F),
        new Part("combina_cereale_0014", "body", 90.00000000F, -45.00000000F, -90.00000000F),
        new Part("combina_cereale_0015", "body", 90.00000000F, -45.00000000F, 180.00000000F),
        new Part("combina_cereale_0016", "body", 0.00000000F, 0.00000000F, -67.50000000F),
        new Part("combina_cereale_0017", "body", 90.00000000F, -22.50000000F, -90.00000000F),
        new Part("combina_cereale_0018", "body", -90.00000000F, 22.50000000F, -90.00000000F),
        new Part("combina_cereale_0019", "body", 90.00000000F, -22.50000000F, 180.00000000F),
        new Part("combina_cereale_0020", "body", 0.00000000F, 0.00000000F, -90.00000000F),
        new Part("combina_cereale_0021", "body", 90.00000000F, 0.00000000F, -90.00000000F),
        new Part("combina_cereale_0022", "body", 22.50000000F, 0.00000000F, -90.00000000F),
        new Part("combina_cereale_0023", "body", -22.50000000F, 0.00000000F, -90.00000000F),
        new Part("combina_cereale_0024", "body", -90.00000000F, 0.00000000F, -90.00000000F),
        new Part("combina_cereale_0025", "body", 0.00000000F, 0.00000000F, -112.50000000F),
        new Part("combina_cereale_0026", "body", 90.00000000F, 22.50000000F, -90.00000000F),
        new Part("combina_cereale_0027", "body", 0.00000000F, 0.00000000F, -135.00000000F),
        new Part("combina_cereale_0028", "body", 90.00000000F, 45.00000000F, -90.00000000F),
        new Part("combina_cereale_0029", "body", 0.00000000F, 0.00000000F, -157.50000000F),
        new Part("combina_cereale_0030", "body", 90.00000000F, 67.50000000F, -90.00000000F),
        new Part("combina_cereale_0031", "body", 0.00000000F, 0.00000000F, -180.00000000F),
        new Part("combina_cereale_0032", "body", -180.00000000F, 90.00000000F, 0.00000000F),
        new Part("combina_cereale_0033", "body", -35.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0034", "body", 13.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0035", "body", 80.50000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0038", "body", 15.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0039", "body", 30.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0040", "body", -12.50000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0042", "body", 5.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0043", "body", 10.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0045", "body", -67.50000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0046", "body", 67.50000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0047", "body", -8.50000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0048", "header_assembly", 0.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0049", "header_assembly", 0.00000000F, -72.50000000F, 0.00000000F),
        new Part("combina_cereale_0050", "header_assembly", 0.00000000F, 72.50000000F, 0.00000000F),
        new Part("combina_cereale_0052", "header_assembly", -15.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0053", "header_assembly", 7.50000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0054", "header_assembly", 30.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0055", "header_assembly", 52.50000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0056", "header_assembly", -5.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0057", "header_assembly", 82.50000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0058", "header_assembly", 15.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0059", "reel", 0.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0062", "reel", -90.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0063", "reel", 90.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0064", "intake_auger", 45.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0065", "unloading_auger", 0.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0068", "unloading_auger", 90.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0069", "unloading_auger", 67.50000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0070", "unloading_auger", 112.50000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0071", "unloading_auger", 135.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0072", "unloading_auger", 157.50000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0073", "unloading_auger", -180.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0074", "wheel_fl", 0.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0079", "wheel_fr", 0.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0084", "wheel_rl", 0.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0089", "wheel_rr", 0.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0094", "seat_driver", 8.50000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0095", "seat_driver", 0.00000000F, 0.00000000F, 0.00000000F),
        new Part("combina_cereale_0096", "seat_driver", -8.00000000F, 0.00000000F, 0.00000000F)
    );
}
